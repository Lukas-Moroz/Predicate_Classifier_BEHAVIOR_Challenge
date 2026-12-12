"""Frozen SigLIP SPATIAL features (pooled embedding + patch-token grids) for every selected row of a samples.parquet.
Chunked and resumable. Protocol: model/experiments/PROTOCOL_V3.md, experiment 2 ("spatial").

Decode / crop / preprocess / row selection / unit+chunk definition are REUSED unchanged from model/extract_features.py
(select, feature_tag, make_units, CropStream) and model/common.py (load_samples, decode_frames, load_encoder,
encode_texts, counterpart_query). Only the encoder call and the storage differ:

* One forward of model.vision_model per batch gives
    pooler_output      (B, D)       == SiglipModel.get_image_features (attention-pooled; same as v1/v2 img_emb)
    last_hidden_state  (B, n*n, Dv) post-layernorm patch tokens (the tokens the MAP head attends over),
  the tokens are reshaped row-major to (B, Dv, n, n) [n = 24 base/16px, 27 so400m/14px] and average-pooled with
  F.adaptive_avg_pool2d to 2x2 and 4x4 grids. Cells are row-major from the TOP-LEFT of the 384x384 processor
  input (the SigLIP processor squashes the crop to 384x384, aspect not preserved).
* Storage (stable dir <feature-root>/<encoder-tag>_<samples-sha16>[selection]/):
    manifest.json            definition (resume refuses on mismatch)
    global.npy   (N, D)  fp32  pooled embedding           } preallocated .npy memmaps, rows in samples.parquet
    grid2x2.npy  (N, 4, Dv) fp16  2x2 cell means          } (selection) order. A chunk's rows are written in place;
    grid4x4.npy  (N, 16, Dv) fp16 4x4 cell means          } chunks/chunk_NNNN.json is written (atomically) only
                                                             after the memmaps are flushed -> resume skips it.
    features.pt (+.json)     sample_id/label/split, img_emb (= global, fp32), text embeddings, counterpart texts,
                             logit scale/bias, encoder identity -- same keys as model/extract_features.py's
                             features.pt, so train.zero_shot(feat) works unchanged; plus grid metadata.
    DONE.json                written last; sha256 of every array file. Do not read the .npy files without it.
  No chunk copies are kept (the memmaps are the only copy) to halve storage.
* Text: SiglipModel.get_text_features for each unique query_text (padding=max_length 64, as v1). Counterparts:
    counterpart_texts/_emb       = common.counterpart_query (v1/v2 definition: "is open" -> "is closed"; None/NaN
                                   for other predicates, so the v1 zero-shot pair is NaN there, exactly as in v1/v2)
    counterpart_ext_texts/_emb   = NEW, not used by v1/v2: open -> "is closed"; inside "X is inside Y" ->
                                   "X is not inside Y"; toggled_on "X is turned on" -> "X is turned off".
* float32 by default; --fp16-autocast only on CUDA, recorded, and part of the dir tag.
* Model never sees t_seconds / phase_name / task / episode.
"""
import argparse
import fcntl
import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_DIR = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model")
if not (HERE / "common.py").exists():  # dev runs from experiments/spatial; GPU jobs run from a frozen code copy
    sys.path.insert(0, str(MODEL_DIR))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch.nn import functional as F  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402

from common import (counterpart_query, encode_texts, load_encoder, load_samples, read_json,  # noqa: E402
                    runtime_info, set_determinism, sha256_file, write_json)
from extract_features import CropStream, feature_tag, make_units, select  # noqa: E402

GRIDS = (2, 4)
ENCODER_TAGS = {"google/siglip-base-patch16-384": "siglip-base-p16-384",
                "google/siglip-so400m-patch14-384": "siglip-so400m-p14-384"}


def counterpart_ext(query_text, predicate):
    """Extended negated template (NEW in the spatial experiment; v1/v2 only had open->closed)."""
    q = query_text.strip().rstrip(".")
    rules = {"open": (" is open", " is closed"), "toggled_on": (" is turned on", " is turned off")}
    if predicate in rules and q.endswith(rules[predicate][0]):
        return q[: -len(rules[predicate][0])] + rules[predicate][1]
    if predicate == "inside" and q.count(" is inside ") == 1:
        return q.replace(" is inside ", " is not inside ")
    return None


def grid_pool(tokens, grids=GRIDS):
    """tokens (B, n*n, D) row-major patches -> {g: (B, g*g, D) float32} cell means (adaptive average pooling)."""
    b, t, d = tokens.shape
    n = int(round(t ** 0.5))
    if n * n != t:
        raise ValueError(f"{t} patch tokens is not a square grid")
    x = tokens.float().reshape(b, n, n, d).permute(0, 3, 1, 2)
    return {g: F.adaptive_avg_pool2d(x, g).flatten(2).transpose(1, 2).contiguous() for g in grids}


def vision_forward(model, pv, fp16_autocast):
    """One vision forward -> (pooled (B,D) fp32, {g: grid (B,g*g,Dv) fp32})."""
    if fp16_autocast and pv.device.type == "cuda":
        with torch.autocast("cuda", dtype=torch.float16):
            out = model.vision_model(pixel_values=pv)
    else:
        out = model.vision_model(pixel_values=pv)
    return out.pooler_output.float(), grid_pool(out.last_hidden_state)


def slice_sha(arrs, rows):
    h = hashlib.sha256()
    for a in arrs:
        h.update(np.ascontiguousarray(a[rows]).tobytes())
    return h.hexdigest()


def encoder_tag(enc_json, tiny):
    if tiny:
        return "TINYRANDOM"
    mid = enc_json["model_id"]
    return ENCODER_TAGS.get(mid, mid.split("/")[-1])


def feature_dir(a, data_sha, enc_json):
    return Path(a.feature_root) / f"{encoder_tag(enc_json, a.tiny_random)}_{feature_tag(data_sha, a)}"


def main(a):
    t0 = time.time()
    data_sha = sha256_file(a.samples)
    enc_json = read_json(a.encoder_json) if not a.tiny_random else {}
    fdir = feature_dir(a, data_sha, enc_json)
    if a.print_dir:
        print(fdir)
        return
    if (fdir / "DONE.json").exists():
        print(f"features already complete: {fdir} (DONE.json present) -- nothing to do", flush=True)
        return
    det = set_determinism(a.seed, a.determinism)
    torch.set_num_threads(a.num_threads)
    df = load_samples(a.samples)
    n_all = len(df)
    df = select(df, a)
    units = make_units(df, a.unit_frames)
    key = df.set_index(["video_path", "decode_frame"]).index
    unit_rows = [np.flatnonzero(key.isin([(video, f) for f in frames])) for video, frames in units]
    chunks = [np.sort(np.concatenate(unit_rows[i:i + a.chunk_units])) for i in range(0, len(units), a.chunk_units)]
    assert sum(map(len, chunks)) == len(df) and len(np.unique(np.concatenate(chunks))) == len(df)
    snap = os.environ.get("ENCODER_SNAPSHOT") if a.tiny_random else enc_json["snapshot_path"]
    cfg = read_json(Path(snap) / "config.json") if snap else {}
    vcfg = cfg.get("vision_config", {})
    if a.tiny_random:
        dims = {"D": 32, "Dv": 32, "patch_grid": 24}
    else:
        dv = int(vcfg.get("hidden_size", 768))
        dims = {"D": dv, "Dv": dv, "patch_grid": int(vcfg.get("image_size", 384)) // int(vcfg.get("patch_size", 16))}
    definition = {"data_sha256": data_sha, "data_path": str(Path(a.samples).resolve()),
                  "selection": {"subset": a.subset, "stride": a.stride, "max_per_split": a.max_per_split,
                                "seed": a.seed, "rows_selected": len(df), "rows_in_table": n_all},
                  "sample_ids_sha256": hashlib.sha256("\n".join(df.sample_id).encode()).hexdigest(),
                  "unit_frames": a.unit_frames, "chunk_units": a.chunk_units, "n_units": len(units),
                  "n_chunks": len(chunks), "fp16_autocast": a.fp16_autocast, "tiny_random": a.tiny_random,
                  "encoder": {k: enc_json.get(k) for k in ("model_id", "revision", "sha256")},
                  "encoder_tag": encoder_tag(enc_json, a.tiny_random), "dims": dims, "grids": list(GRIDS),
                  "arrays": {"global": "global.npy float32 (N, D)",
                             **{f"grid{g}x{g}": f"grid{g}x{g}.npy float16 (N, {g * g}, Dv)" for g in GRIDS}},
                  "format_version": 1}
    cdir = fdir / "chunks"
    cdir.mkdir(parents=True, exist_ok=True)
    # Exclusive lock (Lustre is mounted with flock): two jobs must never write the same memmaps. Released on exit.
    lockf = open(fdir / ".lock", "a+")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"{fdir} is locked by another running extraction; refusing to run concurrently")
    if (fdir / "manifest.json").exists():
        if read_json(fdir / "manifest.json") != json.loads(json.dumps(definition, default=str)):
            raise ValueError(f"{fdir}/manifest.json differs from this run's definition; refusing to mix")
    else:
        write_json(fdir / "manifest.json", definition)
    n = len(df)
    shapes = {"global": ((n, dims["D"]), np.float32),
              **{f"grid{g}x{g}": ((n, g * g, dims["Dv"]), np.float16) for g in GRIDS}}
    mm = {}
    for name, (shape, dt) in shapes.items():
        p = fdir / f"{name}.npy"
        if p.exists():
            mm[name] = np.lib.format.open_memmap(p, mode="r+")
            if mm[name].shape != shape or mm[name].dtype != dt:
                raise ValueError(f"{p}: shape/dtype {mm[name].shape}/{mm[name].dtype} != {shape}/{dt}")
        else:
            mm[name] = np.lib.format.open_memmap(p, mode="w+", dtype=dt, shape=shape)
    todo = [j for j in range(len(chunks)) if not (cdir / f"chunk_{j:04d}.json").exists()]
    print(f"rows={n}/{n_all} videos={df.video_path.nunique()} "
          f"unique_frames={df.groupby('video_path').decode_frame.nunique().sum()} units={len(units)} "
          f"chunks={len(chunks)} todo={len(todo)} workers={a.workers} dims={dims} dir={fdir} "
          f"labels={df.label.value_counts().to_dict()}", flush=True)

    # Fork decode workers BEFORE the encoder / CUDA is initialised (as model/extract_features.py).
    from transformers import AutoImageProcessor
    processor = AutoImageProcessor.from_pretrained(snap, local_files_only=True, use_fast=False)
    batches = None
    if todo:
        todo_units = [units[u] for j in todo for u in range(j * a.chunk_units, min((j + 1) * a.chunk_units, len(units)))]
        loader = DataLoader(CropStream(df, todo_units, processor), batch_size=a.batch_size, num_workers=a.workers,
                            multiprocessing_context="fork" if a.workers > 0 else None,
                            prefetch_factor=4 if a.workers > 0 else None, pin_memory=a.device.startswith("cuda"))
        batches = iter(loader)

    model, processor_check, tokenizer, ident = load_encoder(a.encoder_json, a.tiny_random, a.device)
    if processor_check.to_dict() != processor.to_dict():
        raise AssertionError("worker image processor differs from the encoder's")
    print("encoder", ident["model_id"], ident["revision"], "logit_scale", ident["logit_scale"],
          "logit_bias", ident["logit_bias"], flush=True)

    chunk_of = np.empty(n, np.int64)
    for j, rows in enumerate(chunks):
        chunk_of[rows] = j
    done_rows = {j: 0 for j in todo}
    seen = np.zeros(n, bool)
    absmax = {name: 0.0 for name in shapes}
    t_img, t_enc, n_new, next_log = time.time(), 0.0, 0, a.log_every
    n_todo = sum(len(chunks[j]) for j in todo)
    if batches is not None:
        with torch.no_grad():
            for pos, pv in batches:
                te = time.time()
                pooled, grids = vision_forward(model, pv.to(a.device, non_blocking=True), a.fp16_autocast)
                pooled = pooled.cpu().numpy()
                grids = {g: v.cpu().numpy() for g, v in grids.items()}
                t_enc += time.time() - te
                arrs = {"global": pooled, **{f"grid{g}x{g}": grids[g].astype(np.float16) for g in GRIDS}}
                for name, v in arrs.items():
                    if not np.isfinite(v).all():  # also catches fp16 overflow of the grid cells
                        raise RuntimeError(f"non-finite {name} values (fp32 max|grid2| {np.abs(grids[2]).max():.1f})")
                    absmax[name] = max(absmax[name], float(np.abs(v.astype(np.float32)).max()))
                p = pos.numpy()
                if seen[p].any():
                    raise AssertionError(f"rows embedded twice: {p[seen[p]][:5]}")
                seen[p] = True
                order = np.argsort(p)  # memmap fancy assignment in ascending row order
                for name, v in arrs.items():
                    mm[name][p[order]] = v[order]
                for j in np.unique(chunk_of[p]):
                    done_rows[j] += int((chunk_of[p] == j).sum())
                    if done_rows[j] == len(chunks[j]):
                        rows = chunks[j]
                        for m in mm.values():
                            m.flush()
                        marker = {"chunk": int(j), "n_rows": int(len(rows)), "first_row": int(rows[0]),
                                  "last_row": int(rows[-1]),
                                  "sample_ids_sha256": hashlib.sha256("\n".join(df.sample_id.iloc[rows]).encode()).hexdigest(),
                                  "data_sha256": slice_sha([mm[k] for k in sorted(mm)], rows),
                                  "slurm_job_id": os.environ.get("SLURM_JOB_ID"), "time": time.strftime("%F %T")}
                        tmp = cdir / f".chunk_{j:04d}.json.tmp"
                        write_json(tmp, marker)
                        os.replace(tmp, cdir / f"chunk_{j:04d}.json")
                        del done_rows[j]
                        print(f"  chunk {j:04d} saved ({len(rows)} rows)", flush=True)
                n_new += len(p)
                if n_new >= next_log:
                    el = time.time() - t_img
                    mem = (f" cuda_max_alloc {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB"
                           if a.device.startswith("cuda") else "")
                    print(f"  images {n_new}/{n_todo}  {n_new / el:.1f} img/s  elapsed {el:.0f}s  "
                          f"encoder busy {t_enc / el:.0%}{mem}", flush=True)
                    next_log += a.log_every
        if done_rows:
            raise RuntimeError(f"incomplete chunks after decoding: {sorted(done_rows)[:5]}")
    el = time.time() - t_img
    print(f"spatial embedding done: {n_new} new rows in {el:.1f}s ({n_new / max(el, 1e-9):.1f} img/s; "
          f"encoder busy {t_enc / max(el, 1e-9):.0%}) absmax={absmax}", flush=True)

    # ---- verify every chunk marker against the memmaps, then assemble
    for m in mm.values():
        m.flush()
    for j, rows in enumerate(chunks):
        mk = read_json(cdir / f"chunk_{j:04d}.json")
        if mk["sample_ids_sha256"] != hashlib.sha256("\n".join(df.sample_id.iloc[rows]).encode()).hexdigest():
            raise AssertionError(f"chunk {j} sample_id mismatch")
        if mk["data_sha256"] != slice_sha([mm[k] for k in sorted(mm)], rows):
            raise AssertionError(f"chunk {j}: array content differs from its marker (corrupt or concurrent write)")
    img = torch.from_numpy(np.array(mm["global"], dtype=np.float32))
    if not torch.isfinite(img).all() or (img.abs().sum(1) == 0).any():  # zero row = never written
        raise RuntimeError("missing or non-finite pooled embeddings after assembly")
    for name in mm:
        if name != "global":
            for s in range(0, n, 4096):  # blockwise: never load a whole grid array into RAM
                blk = np.asarray(mm[name][s:s + 4096], dtype=np.float32)
                if not np.isfinite(blk).all() or (np.abs(blk).reshape(len(blk), -1).sum(1) == 0).any():
                    raise RuntimeError(f"{name}: missing or non-finite rows in [{s}, {s + len(blk)})")

    queries = sorted(df.query_text.unique())
    pred_of = df.drop_duplicates("query_text").set_index("query_text").predicate
    txt = encode_texts(model, tokenizer, queries, a.device)

    def counter_emb(texts):
        full = torch.full_like(txt, float("nan"))
        have = [i for i, c in enumerate(texts) if c is not None]
        if have:
            full[torch.tensor(have)] = encode_texts(model, tokenizer, [texts[i] for i in have], a.device)
        return full

    counter = [counterpart_query(q, pred_of[q]) for q in queries]
    counter_x = [counterpart_ext(q, pred_of[q]) for q in queries]
    qindex = {q: i for i, q in enumerate(queries)}
    resumed = len(todo) < len(chunks)
    out = {
        "sample_id": df.sample_id.tolist(), "label": torch.tensor(df.label.to_numpy()), "split": df.split.tolist(),
        "predicate": df.predicate.tolist(), "task_id": torch.tensor(df.task_id.to_numpy()),
        "img_emb": img, "txt_emb": txt, "query_texts": queries,
        "query_index": torch.tensor([qindex[q] for q in df.query_text], dtype=torch.long),
        "counterpart_texts": counter, "counterpart_emb": counter_emb(counter),
        "counterpart_ext_texts": counter_x, "counterpart_ext_emb": counter_emb(counter_x),
        "logit_scale_exp": float(np.exp(ident["logit_scale"])), "logit_bias": ident["logit_bias"],
        "grids": {f"grid{g}x{g}": {"file": f"grid{g}x{g}.npy", "cells": g * g, "order": "row-major from top-left"}
                  for g in GRIDS},
        "patch_grid": dims["patch_grid"], "absmax_this_invocation": absmax,
        "encoder": ident, "data_path": str(Path(a.samples).resolve()), "data_sha256": data_sha,
        "selection": definition["selection"], "definition": definition,
        "config": {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(a).items()},
        "determinism": det, "runtime": runtime_info(), "resumed_from_existing_chunks": resumed,
        "timing_this_invocation": {"new_rows": n_new, "image_seconds": el, "encoder_seconds": t_enc},
        "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
    }
    torch.save(out, fdir / "features.pt.tmp")
    os.replace(fdir / "features.pt.tmp", fdir / "features.pt")
    del mm
    shas = {name: sha256_file(fdir / f"{name}.npy") for name in shapes}
    shas["features.pt"] = sha256_file(fdir / "features.pt")
    meta = {k: v for k, v in out.items() if k not in ("img_emb", "txt_emb", "counterpart_emb", "counterpart_ext_emb",
                                                      "query_index", "label", "split", "sample_id", "predicate",
                                                      "task_id")}
    meta.update({"n_rows": n, "file_sha256": shas, "seconds_this_invocation": time.time() - t0})
    write_json(fdir / "features.json", meta)
    write_json(fdir / "DONE.json", {"dir": str(fdir), "sha256": shas, "n_rows": n, "dims": dims,
                                    "encoder": definition["encoder"], "resumed": resumed, "time": time.strftime("%F %T")})
    print(f"saved {fdir} rows={n} sha256={shas} in {meta['seconds_this_invocation']:.1f}s (resumed={resumed})",
          flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", type=Path, required=True)
    ap.add_argument("--encoder-json", type=Path, required=True)
    ap.add_argument("--feature-root", type=Path, default=HERE / "features")
    ap.add_argument("--print-dir", action="store_true", help="only print the feature directory for these args")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--workers", type=int, default=6, help="decode/preprocess worker processes (0 = in-process)")
    ap.add_argument("--unit-frames", type=int, default=512, help="distinct frames per decode work unit")
    ap.add_argument("--chunk-units", type=int, default=4, help="units per resumable chunk")
    ap.add_argument("--num-threads", type=int, default=2, help="torch threads in the main process")
    ap.add_argument("--subset", type=int, default=0, help="stratified subset size (0 = all rows)")
    ap.add_argument("--stride", type=int, default=1, help="keep every k-th sampled frame per episode")
    ap.add_argument("--max-per-split", type=int, default=0, help="seeded row cap per split (0 = no cap)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fp16-autocast", action="store_true")
    ap.add_argument("--determinism", choices=["strict", "warn"], default="strict")
    ap.add_argument("--tiny-random", action="store_true", help="PLUMBING ONLY: random tiny SigLIP")
    ap.add_argument("--log-every", type=int, default=2000)
    main(ap.parse_args())
