"""Shared definitions for the SigLIP fine-tuning experiment (see DESIGN.md; every constant here is pre-registered there).

Nothing in model/ or the other experiment folders is edited: v3_joint/loto_v3.py is imported read-only for the data
rules (usable / pool / role / t_norm) and for the baseline head fit, so the rows and the baseline are the team's own.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE_DIR = Path(__file__).resolve().parent                     # where this code lives (a frozen snapshot dir inside runs/ for jobs)
EXP = Path(os.environ.get("FT_EXP", CODE_DIR))                  # the experiment folder (plan/, cache/, runs/)
MODEL_DIR = EXP.parents[1]
V2 = MODEL_DIR.parent
V3_DIR = MODEL_DIR / "experiments" / "v3_joint"
for p in (str(MODEL_DIR), str(V3_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

FEAT_TAG = "868c803f10b2c2c1"                      # open_v2 frozen features (job 15697612), same encoder as the baseline
SRC = f"{MODEL_DIR}/features/{FEAT_TAG}/features.pt::{V2}/train_sets/open_v2/samples.parquet"
BASELINE_CFG_ID = "A_mlp256_do0.5_wd0.01_ep20"     # frozen v3_joint winner (v3_joint/RESULTS.md)
N_FOLDS = 4
STRIDE = 4                                         # keep every 4th distinct sampled frame per episode (see DESIGN.md)
SCENE_ORDER = ["house_single_floor", "house_double_floor_lower", "restaurant_diner"]
IMG = 384
SEED = 0

# Complete, fixed candidate list. Each is run for EPOCHS passes over the fold's training subset; the logits at the end
# of epochs 1..EPOCHS are stored (epoch 0 = untouched model, a precision control, never selectable).
EPOCHS = 3
N_TRAIN_BLOCKS = 4
FT_CONFIGS = {
    "last4_lr1e-5": {"blocks": N_TRAIN_BLOCKS, "lr_backbone": 1e-5, "lr_head": 1e-4},
    "last4_lr3e-5": {"blocks": N_TRAIN_BLOCKS, "lr_backbone": 3e-5, "lr_head": 1e-4},
}
CONFIG_ORDER = list(FT_CONFIGS)
FT_FIXED = {"batch_size": 32, "weight_decay": 0.01, "warmup_steps": 100, "grad_clip": 1.0, "seed": SEED,
            "head": {"hidden": 256, "dropout": 0.5}}


def log(*a):
    import time

    print(time.strftime("[%F %T]"), *a, flush=True)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def code_sha(files=("ftlib.py", "ft.py", "build_cache.py")):
    h = hashlib.sha256()
    for f in files:
        h.update((CODE_DIR / f).read_bytes())
    return h.hexdigest()


def atomic_write_json(path, obj):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True, default=_jd) + "\n")
    tmp.replace(path)


def _jd(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))


# ------------------------------------------------------------------------------------------------------- data
def load_table(src=SRC, need_inputs=False):
    """(df, X, meta, feat_extra). df = loto_v3.load_data table (row i <-> feature row i); df['usable'], df['pool'] as in LOTO.

    feat_extra: txt_emb [Q,768], query_index [N] (both from the frozen features), logit constants.
    """
    import torch

    import loto_v3 as L

    sources = L.parse_sources([src])
    df, _X, _zs, meta = L.load_data(sources, need_inputs=False)   # (input C / concatenated copies are not needed here: memory)
    feat = torch.load(sources[0][0], map_location="cpu", weights_only=False)
    assert list(feat["sample_id"]) == list(df.sample_id), "feature order != table order"
    extra = {"txt_emb": feat["txt_emb"].float(), "query_index": feat["query_index"].long(),
             "query_texts": list(feat["query_texts"]), "img_emb": feat["img_emb"].float()}
    X = {}
    if need_inputs:   # input A exactly as loto_v3.load_data builds it (train.build_inputs on the same features)
        from train import build_inputs

        X["A"] = build_inputs({"img_emb": feat["img_emb"], "txt_emb": feat["txt_emb"], "query_index": feat["query_index"]})
    del feat
    return df, X, meta, extra


def stride_mask(df, k=STRIDE):
    """Rows whose frame is every k-th DISTINCT sampled frame (dense rank of decode_frame, phase 0) of its (task, episode),
    ranked over ALL pool rows of the episode (so the choice does not depend on labels or flags)."""
    pool = df[df.pool]
    rank = pool.groupby(["task_id", "episode_id"]).decode_frame.rank(method="dense").astype(int) - 1
    m = np.zeros(len(df), bool)
    m[pool.index[(rank % k == 0).to_numpy()]] = True
    return m


def assign_folds(df, n_folds=N_FOLDS):
    """Deterministic task-grouped folds from scene + usable-row counts ONLY (no model output, no label rate).

    Tasks of the pool (non-held-out, train/val split) are ordered by scene (SCENE_ORDER), then by descending usable rows,
    then task id; fold = snake order 0,1,..,n-1,n-1,..,0,0,1,.. over that single list.
    """
    u = df[df.pool & df.usable]
    cnt = u.groupby("task_id").size()
    scene = df[df.pool].groupby("task_id").scene.first()
    order = sorted(cnt.index, key=lambda t: (SCENE_ORDER.index(scene[t]), -int(cnt[t]), int(t)))
    snake = list(range(n_folds)) + list(range(n_folds - 1, -1, -1))
    return {int(t): snake[i % len(snake)] for i, t in enumerate(order)}


def build_plan(df):
    folds = assign_folds(df)
    sub = stride_mask(df) & df.pool.to_numpy() & df.usable.to_numpy()
    s = df[sub].copy()
    s["row"] = s.index.to_numpy()
    s["fold"] = s.task_id.map(folds).astype(int)
    keep = ["sample_id", "row", "task_id", "episode_id", "fold", "scene", "label", "role", "t_norm", "video_path",
            "decode_frame", "crop_x0", "crop_y0", "crop_x1", "crop_y1", "object_category"]
    return folds, s[keep].reset_index(drop=True)


def plan_dir():
    return EXP / "plan"


def load_plan():
    d = plan_dir()
    meta = json.loads((d / "PLAN.json").read_text())
    return meta, pd.read_parquet(d / "subset.parquet")
