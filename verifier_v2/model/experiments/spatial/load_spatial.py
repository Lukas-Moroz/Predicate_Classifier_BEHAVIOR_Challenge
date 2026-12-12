"""Reader for experiments/spatial feature dirs (format: README.md). For the LOTO trainer; no training here.

    from load_spatial import load_spatial
    feat = load_spatial(".../features/siglip-base-p16-384_9fef69e4b599e892")
    feat["img_emb"]   (N, D)  float32 torch tensor   pooled SigLIP embedding (== v1/v2 img_emb definition)
    feat["grid2x2"]   (N, 4, Dv)  float16 np.memmap  (read-only; index rows, then .astype(np.float32))
    feat["grid4x4"]   (N, 16, Dv) float16 np.memmap
    + every key of features.pt (sample_id, label, split, predicate, task_id, txt_emb, query_index, counterpart_*,
      logit_scale_exp, logit_bias, encoder, ...). train.zero_shot(feat) from model/train.py works unchanged.

Refuses a dir without DONE.json, verifies array shapes against features.pt, and (verify=True) the sha256 of every
file against DONE.json (slow for the multi-GB grid files; off by default).
Optionally aligns to a samples DataFrame: rows=align_to(feat, df) -> positions of df.sample_id in the feature rows.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

MODEL_DIR = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model")


def load_spatial(fdir, verify=False):
    fdir = Path(fdir)
    done_p = fdir / "DONE.json"
    if not done_p.exists():
        raise FileNotFoundError(f"{fdir}: no DONE.json -- extraction incomplete, arrays must not be used")
    done = json.loads(done_p.read_text())
    if verify:
        if str(MODEL_DIR) not in sys.path:
            sys.path.insert(0, str(MODEL_DIR))
        from common import sha256_file
        for name, want in done["sha256"].items():
            got = sha256_file(fdir / (name if name.endswith(".pt") else f"{name}.npy"))
            if got != want:
                raise ValueError(f"{fdir}/{name}: sha256 {got} != DONE.json {want}")
    feat = torch.load(fdir / "features.pt", map_location="cpu", weights_only=False)
    n = len(feat["sample_id"])
    for name in feat["grids"]:
        arr = np.load(fdir / f"{name}.npy", mmap_mode="r")
        cells = feat["grids"][name]["cells"]
        if arr.shape[:2] != (n, cells) or arr.dtype != np.float16:
            raise ValueError(f"{fdir}/{name}.npy shape {arr.shape} {arr.dtype} != ({n}, {cells}, Dv) float16")
        feat[name] = arr
    if feat["img_emb"].shape[0] != n:
        raise ValueError("img_emb rows != sample_id rows")
    feat["feature_dir"] = str(fdir)
    feat["done"] = done
    return feat


def align_to(feat, df):
    """Row positions in the feature arrays for each df.sample_id (raises if any is missing)."""
    pos = {s: i for i, s in enumerate(feat["sample_id"])}
    missing = [s for s in df.sample_id if s not in pos]
    if missing:
        raise KeyError(f"{len(missing)} sample_ids missing from {feat['feature_dir']}, e.g. {missing[:3]}")
    return np.array([pos[s] for s in df.sample_id], dtype=np.int64)


def concat_inputs(feat, rows, grid="grid2x2", normalize=True):
    """[global, grid-flattened] for the linear/MLP heads of PROTOCOL_V3 exp. 2 (float32 torch tensor).
    normalize: L2-normalise the global vector and each cell (as v1/v2 normalise img_emb)."""
    g = feat["img_emb"][torch.as_tensor(rows)].float()
    c = torch.from_numpy(np.asarray(feat[grid][np.sort(rows)], dtype=np.float32))
    c = c[torch.as_tensor(np.argsort(np.argsort(rows)))]  # memmap reads in ascending order, restore order
    if normalize:
        g = torch.nn.functional.normalize(g, dim=-1)
        c = torch.nn.functional.normalize(c, dim=-1)
    return torch.cat([g, c.flatten(1)], 1)
