"""Frozen SigLIP image/text embeddings for every row of a samples.parquet.

* Decodes each needed frame from video_path at native resolution (PyAV, PTS-checked; see common.decode_frames),
  crops by crop_x0..crop_y1, applies the snapshot's SigLIP image processor (resize 384x384, mean/std 0.5).
* Image embedding = SiglipModel.get_image_features (attention-pooled, same space as text). Text embedding =
  SiglipModel.get_text_features for each unique query_text (and its closed counterpart for the zero-shot pair).
* float32 by default; --fp16-autocast only on CUDA and recorded.
* ALL rows are embedded, including label -1 (kept for diagnostics; train.py excludes them from fitting).
* Model never sees t_seconds / phase_name / task / episode.
"""
import argparse
import time
from pathlib import Path

import numpy as np
import torch

from common import (DEFAULT_ENCODER_JSON, MODEL_DIR, counterpart_query, encode_images, encode_texts, iter_crops,
                    load_encoder, load_samples, runtime_info, set_determinism, sha256_file, write_json)


def subset_rows(df, n, seed):
    """Deterministic small subset for CPU plumbing runs: stratified over split x label, whole table order kept."""
    groups = list(df.groupby(["split", "label"]))
    per = max(1, n // max(1, len(groups)))
    idx = np.concatenate([g.sample(min(per, len(g)), random_state=seed).index.to_numpy() for _, g in groups])
    return df.loc[np.sort(idx)]


def main(a):
    t0 = time.time()
    det = set_determinism(a.seed, a.determinism)
    torch.set_num_threads(a.num_threads)
    df = load_samples(a.samples)
    data_sha = sha256_file(a.samples)
    if a.subset:
        df = subset_rows(df, a.subset, a.seed)
    df = df.reset_index(drop=True)
    print(f"rows={len(df)} videos={df.video_path.nunique()} labels={df.label.value_counts().to_dict()}", flush=True)

    model, processor, tokenizer, ident = load_encoder(a.encoder_json, a.tiny_random, a.device)
    print("encoder", ident["model_id"], ident["revision"], "logit_scale", ident["logit_scale"],
          "logit_bias", ident["logit_bias"], flush=True)

    # ---- text
    queries = sorted(df.query_text.unique())
    counter = [counterpart_query(q, p) for q, p in
               df.drop_duplicates("query_text").set_index("query_text").loc[queries, "predicate"].items()]
    txt = encode_texts(model, tokenizer, queries, a.device)
    have_cp = [c is not None for c in counter]
    cp_txt = encode_texts(model, tokenizer, [c for c in counter if c is not None], a.device)
    cp_full = torch.full_like(txt, float("nan"))
    if have_cp and any(have_cp):
        cp_full[torch.tensor(have_cp)] = cp_txt
    qindex = {q: i for i, q in enumerate(queries)}
    query_index = torch.tensor([qindex[q] for q in df.query_text], dtype=torch.long)

    # ---- images
    dim = model.config.vision_config.hidden_size if hasattr(model.config, "vision_config") else None
    img = torch.full((len(df), txt.shape[1]), float("nan"))
    done = np.zeros(len(df), bool)
    batch_pos, batch_img = [], []
    t_img = time.time()

    def flush():
        emb = encode_images(model, processor, batch_img, a.device, a.fp16_autocast)
        img[torch.tensor(batch_pos)] = emb
        done[batch_pos] = True
        batch_pos.clear(); batch_img.clear()

    for k, (pos, crop) in enumerate(iter_crops(df)):
        batch_pos.append(pos); batch_img.append(crop)
        if len(batch_pos) == a.batch_size:
            flush()
        if (k + 1) % a.log_every == 0:
            el = time.time() - t_img
            print(f"  images {k + 1}/{len(df)}  {(k + 1) / el:.1f} img/s  elapsed {el:.0f}s", flush=True)
    if batch_pos:
        flush()
    if not done.all() or not torch.isfinite(img).all():
        raise RuntimeError(f"missing image embeddings for {int((~done).sum())} rows")
    print(f"image embedding done: {len(df)} rows in {time.time() - t_img:.1f}s", flush=True)

    out = {
        "sample_id": df.sample_id.tolist(),
        "label": torch.tensor(df.label.to_numpy()),
        "split": df.split.tolist(),
        "img_emb": img, "txt_emb": txt, "query_texts": queries, "query_index": query_index,
        "counterpart_texts": counter, "counterpart_emb": cp_full,
        "logit_scale_exp": float(np.exp(ident["logit_scale"])), "logit_bias": ident["logit_bias"],
        "encoder": ident, "data_path": str(Path(a.samples).resolve()), "data_sha256": data_sha,
        "subset": a.subset, "config": {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(a).items()},
        "determinism": det, "runtime": runtime_info(), "vision_hidden": dim,
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    torch.save(out, a.out)
    meta = {k: v for k, v in out.items() if k not in ("img_emb", "txt_emb", "counterpart_emb", "query_index",
                                                      "label", "split", "sample_id")}
    meta.update({"n_rows": len(df), "feature_file_sha256": sha256_file(a.out), "seconds": time.time() - t0})
    write_json(Path(a.out).with_suffix(".json"), meta)
    print(f"saved {a.out} sha256={meta['feature_file_sha256']} in {meta['seconds']:.1f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--samples", type=Path, default=MODEL_DIR.parent / "data/samples.parquet")
    ap.add_argument("--encoder-json", type=Path, default=DEFAULT_ENCODER_JSON)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--num-threads", type=int, default=8)
    ap.add_argument("--subset", type=int, default=0, help="stratified subset size (0 = all rows)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fp16-autocast", action="store_true")
    ap.add_argument("--determinism", choices=["strict", "warn"], default="strict")
    ap.add_argument("--tiny-random", action="store_true", help="PLUMBING ONLY: random tiny SigLIP")
    ap.add_argument("--log-every", type=int, default=500)
    main(ap.parse_args())
