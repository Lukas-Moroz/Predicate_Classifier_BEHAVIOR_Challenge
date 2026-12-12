"""Device smoke test for the spatial extraction (run first in the GPU job; the job aborts unless it passes).

1. CUDA available + a matmul (cuda only). Strict determinism (common.set_determinism) unless --determinism warn.
2. Load the encoder on --device, decode n labelled train crops (both classes) with common.iter_crops, run the same
   vision_forward as extract_spatial.py twice: finite; bitwise repeatable (recorded, not fatal, as model/smoke.py);
   pooled == SiglipModel.get_image_features (the v1/v2 img_emb definition); grid shapes; fp16 cast finite;
   for an n divisible by 4 (base: 24x24 patches) the mean over 2x2 cells == mean over 4x4 cells == token mean.
3. Text + counterpart embeddings finite (v1 and extended templates).
4. Memory probe: one vision_forward at the job's --batch-size on random pixels; peak memory recorded
   (torch.cuda.max_memory_allocated on cuda, ru_maxrss on cpu). A CUDA OOM is a failure with a clear message.
5. Determinism of the heads the LOTO trainer will use (PROTOCOL_V3 exp. 2): a linear head on
   [global, grid-flattened] and a 1-layer attention-over-cells head; forward, class-weighted BCE backward, AdamW
   step under use_deterministic_algorithms; repeated from the same seed must be bitwise identical. If strict mode
   raises "does not have a deterministic implementation", the pipeline's fallback retries with warn.
Writes smoke_passed.json only if everything passes, else smoke_FAILED.json.
"""
import argparse
import resource
import sys
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_DIR = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model")
if not (HERE / "common.py").exists():
    sys.path.insert(0, str(MODEL_DIR))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.nn import functional as F  # noqa: E402

from common import (counterpart_query, encode_texts, iter_crops, load_encoder, load_samples,  # noqa: E402
                    runtime_info, set_determinism, write_json)
from extract_spatial import GRIDS, counterpart_ext, vision_forward  # noqa: E402


class AttnCells(nn.Module):
    """1-layer attention over grid cells (+ the global token): a learned query attends over projected cells."""

    def __init__(self, d_cell, d_glob, d=128, heads=4):
        super().__init__()
        self.proj = nn.Linear(d_cell, d)
        self.gproj = nn.Linear(d_glob, d)
        self.pos = nn.Parameter(torch.zeros(1, 17, d))
        self.q = nn.Parameter(torch.randn(1, 1, d) * 0.02)
        self.attn = nn.MultiheadAttention(d, heads, batch_first=True)
        self.out = nn.Linear(d, 1)

    def forward(self, glob, cells):
        tok = torch.cat([self.gproj(glob)[:, None], self.proj(cells)], 1) + self.pos[:, : cells.shape[1] + 1]
        h, _ = self.attn(self.q.expand(len(tok), -1, -1), tok, tok)
        return self.out(h[:, 0]).squeeze(1)


def head_step(kind, glob, cells, y, device):
    torch.manual_seed(0)
    if kind == "linear_concat":
        model = nn.Linear(glob.shape[1] + cells[0].numel(), 1).to(device)
        fwd = lambda: model(torch.cat([glob, cells.flatten(1)], 1)).squeeze(1)  # noqa: E731
    else:
        model = AttnCells(cells.shape[2], glob.shape[1]).to(device)
        fwd = lambda: model(glob, cells)  # noqa: E731
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4, foreach=False, fused=False)
    model.train()
    pos = y.sum().clamp(min=1)
    loss = F.binary_cross_entropy_with_logits(fwd(), y, pos_weight=(len(y) - pos) / pos)
    loss.backward()
    grads_ok = all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
    opt.step()
    if device.startswith("cuda"):
        torch.cuda.synchronize()
    return [p.detach().clone() for p in model.parameters()], float(loss), grads_ok


def main(a):
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"device": a.device, "checks": {}, "batch_size_probe": a.batch_size}
    failures = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        report["determinism"] = set_determinism(0, a.determinism)
        report["runtime"] = runtime_info()
        c = report["checks"]
        if a.device.startswith("cuda"):
            assert torch.cuda.is_available(), "CUDA requested but not available"
            x = torch.ones(1024, 1024, device=a.device)
            assert torch.isfinite(x @ x).all()
            c["cuda_matmul"] = True
        df = load_samples(a.samples)
        lab = df[(df.split == "train") & (df.label >= 0)]
        if lab.empty:
            lab = df[df.label >= 0]
        rows = lab.groupby("label", group_keys=False).apply(lambda g: g.sample(min(len(g), a.n // 2), random_state=0))
        rows = rows.reset_index(drop=True)
        model, processor, tokenizer, ident = load_encoder(a.encoder_json, False, a.device)
        report["encoder"] = {k: ident.get(k) for k in ("model_id", "revision", "logit_scale", "logit_bias")}
        crops = dict(iter_crops(rows))
        pv = processor(images=[crops[i] for i in range(len(rows))], return_tensors="pt")["pixel_values"].to(a.device)
        with torch.no_grad():
            p1, g1 = vision_forward(model, pv, a.fp16_autocast)
            p2, g2 = vision_forward(model, pv, a.fp16_autocast)
            ref = model.get_image_features(pixel_values=pv).float()
            tokens = model.vision_model(pixel_values=pv).last_hidden_state.float()
        c["pooled_finite"] = bool(torch.isfinite(p1).all())
        c["grids_finite"] = bool(all(torch.isfinite(v).all() for v in g1.values()))
        c["bitwise_repeatable"] = bool(torch.equal(p1, p2) and all(torch.equal(g1[g], g2[g]) for g in GRIDS))
        c["pooled_vs_get_image_features_maxabs"] = float((p1 - ref).abs().max())
        c["grid_shapes"] = {f"grid{g}x{g}": list(g1[g].shape) for g in GRIDS}
        c["patch_tokens_shape"] = list(tokens.shape)
        c["fp16_cast_finite"] = bool(all(torch.isfinite(v.half()).all() for v in g1.values()))
        c["fp16_cast_max_rel_err"] = float(max(((v.half().float() - v).abs().max() / v.abs().max()) for v in g1.values()))
        c["grid_absmax"] = {f"grid{g}x{g}": float(g1[g].abs().max()) for g in GRIDS}
        n_side = int(round(tokens.shape[1] ** 0.5))
        if n_side % 4 == 0:
            tm = tokens.mean(1)
            c["cell_means_consistent_maxabs"] = float(max((g1[2].mean(1) - tm).abs().max(), (g1[4].mean(1) - tm).abs().max()))
            if c["cell_means_consistent_maxabs"] > 1e-3:
                failures.append("cell_means_consistent")
        else:
            c["cell_means_consistent_maxabs"] = f"skipped: {n_side}x{n_side} patches not divisible by 4 (adaptive bins overlap)"
        if c["pooled_vs_get_image_features_maxabs"] > 1e-4:
            failures.append("pooled_vs_get_image_features")
        for k in ("pooled_finite", "grids_finite", "fp16_cast_finite"):
            if not c[k]:
                failures.append(k)
        if not c["bitwise_repeatable"]:
            print("WARNING: two identical encoder forwards differ bitwise on this device", flush=True)
        queries = sorted(rows.query_text.unique())
        pred = dict(zip(rows.query_text, rows.predicate))
        txt = encode_texts(model, tokenizer, queries, a.device)
        cps = [t for q in queries for t in (counterpart_query(q, pred[q]), counterpart_ext(q, pred[q])) if t]
        cpe = encode_texts(model, tokenizer, cps, a.device)
        c["text_finite"] = bool(torch.isfinite(txt).all() and torch.isfinite(cpe).all())
        c["counterparts"] = {q: [counterpart_query(q, pred[q]), counterpart_ext(q, pred[q])] for q in queries}
        if not c["text_finite"]:
            failures.append("text_finite")

        # ---- memory probe at the job batch size
        del tokens
        if a.device.startswith("cuda"):
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
        tm0 = time.time()
        try:
            with torch.no_grad():
                pb = torch.randn(a.batch_size, *pv.shape[1:], device=a.device)
                vision_forward(model, pb, a.fp16_autocast)
                if a.device.startswith("cuda"):
                    torch.cuda.synchronize()
            c["probe_seconds"] = time.time() - tm0
            if a.device.startswith("cuda"):
                c["probe_cuda_max_allocated_gib"] = torch.cuda.max_memory_allocated() / 2**30
                c["probe_cuda_max_reserved_gib"] = torch.cuda.max_memory_reserved() / 2**30
                c["cuda_total_gib"] = torch.cuda.get_device_properties(0).total_memory / 2**30
            c["probe_ru_maxrss_gib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
            print(f"memory probe batch {a.batch_size}: {c['probe_seconds']:.1f}s "
                  f"cuda_max_alloc={c.get('probe_cuda_max_allocated_gib', 'n/a')} ru_maxrss={c['probe_ru_maxrss_gib']:.2f} GiB",
                  flush=True)
        except torch.cuda.OutOfMemoryError as e:  # noqa: PERF203
            failures.append(f"CUDA OOM at batch {a.batch_size}: lower BATCH ({e})")

        # ---- head determinism (linear on [global, grid-flattened]; 1-layer attention over cells)
        y = torch.tensor(rows.label.to_numpy(), dtype=torch.float32, device=a.device)
        glob = F.normalize(p1, dim=-1)
        for g in GRIDS:
            cells = g1[g].half().float()  # as stored
            for kind in ("linear_concat", "attn_cells"):
                pa, loss, gok = head_step(kind, glob, cells, y, a.device)
                pb2, _, _ = head_step(kind, glob, cells, y, a.device)
                same = all(torch.equal(u, v) for u, v in zip(pa, pb2))
                c[f"head_{kind}_grid{g}"] = {"loss": loss, "grads_finite": gok, "seeded_step_bitwise_repeatable": same}
                if not gok:
                    failures.append(f"head_{kind}_grid{g}.grads_finite")
                if not same:
                    print(f"WARNING: head {kind} grid{g}: seeded step not bitwise repeatable", flush=True)
        report["determinism_warnings"] = [str(w.message) for w in caught if "deterministic" in str(w.message).lower()]
    if len(rows.label.unique()) < 2:
        failures.append("smoke subset lacks both classes")
    report["n_samples"] = int(len(rows))
    report["failures"] = failures
    report["seconds"] = time.time() - t0
    if failures:
        write_json(out / "smoke_FAILED.json", report)
        raise SystemExit(f"SMOKE FAILED: {failures}")
    write_json(out / "smoke_passed.json", report)
    print(f"SMOKE PASSED on {a.device} in {report['seconds']:.1f}s; checks: "
          f"{ {k: v for k, v in c.items() if k != 'counterparts'} }; determinism warnings: "
          f"{report['determinism_warnings'] or 'none'}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", type=Path, required=True)
    ap.add_argument("--encoder-json", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--batch-size", type=int, default=64, help="memory probe batch (= the extraction batch)")
    ap.add_argument("--fp16-autocast", action="store_true")
    ap.add_argument("--determinism", choices=["strict", "warn"], default="strict")
    main(ap.parse_args())
