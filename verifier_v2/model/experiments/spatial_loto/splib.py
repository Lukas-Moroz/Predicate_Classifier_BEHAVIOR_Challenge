"""Shared pieces for spatial_loto (data, inputs, heads, fitting, selection helpers). See DESIGN.md.

Reuses v3_joint/loto_v3.py by import (never edited, bytecode not written); its sha256 is pinned below.
"""
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EXPS = HERE.parent
V3DIR = EXPS / "v3_joint"
SPDIR = EXPS / "spatial"
sys.path.insert(0, str(V3DIR))
sys.path.insert(0, str(SPDIR))
import loto_v3 as L3  # noqa: E402  (also puts model/ on sys.path: common, train, evaluate)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

L3_SHA256 = "8ff55f0a74c10fd733120f0c20f2adbba096bc78ea5bdd4d61d6d3fa70dbc005"
_got = hashlib.sha256((V3DIR / "loto_v3.py").read_bytes()).hexdigest()
if _got != L3_SHA256 and not os.environ.get("ALLOW_V3_DRIFT"):
    raise SystemExit(f"v3_joint/loto_v3.py changed (sha256 {_got} != pinned {L3_SHA256}); set ALLOW_V3_DRIFT=1 to override")

FEATURE_ROOT = SPDIR / "features"
DATASETS = [("open_hard", "9fef69e4b599e892"), ("inside_v2", "c35f132610185082"), ("toggled_v1", "6ef453ca33781003")]
TAGS = ("siglip-base-p16-384", "siglip-so400m-p14-384")
FIXED = L3.FIXED
TIE_EPS = L3.TIE_EPS

# input name -> spec. c: add the two zero-shot scalars (query, counterpart_ext); grid: cell grid; attn: attention head.
INPUTS = {
    "G": {"c": False, "grid": None}, "GC": {"c": True, "grid": None},
    "S2": {"c": False, "grid": "grid2x2"}, "S2C": {"c": True, "grid": "grid2x2"},
    "S4": {"c": False, "grid": "grid4x4"}, "S4C": {"c": True, "grid": "grid4x4"},
    "AT": {"c": False, "grid": "grid4x4"}, "ATC": {"c": True, "grid": "grid4x4"},
}
INPUT_RANK = {"A": 0, "G": 0, "GC": 1, "S2": 2, "S2C": 3, "S4": 4, "S4C": 5, "AT": 6, "ATC": 7}
HEAD_RANK = {"linear": 0, "mlp64": 1, "mlp256": 2, "attn": 3}
SOURCE_RANK = {"v3_joint": 0, TAGS[0]: 1, TAGS[1]: 2}


def log(*a):
    print(time.strftime("[%F %T]"), *a, flush=True)


# ------------------------------------------------------------------------------------------------ configs
def spatial_configs():
    out = []
    for inp in ("G", "GC"):   # full v3_joint grid
        for c in L3.all_configs():
            if c["input"] == "A":
                out.append({**c, "input": inp, "id": inp + c["id"][1:]})
    for inp in ("S2", "S2C", "S4", "S4C"):
        out.append({"input": inp, "head": "linear", "hidden": None, "dropout": None, "weight_decay": 1e-2, "epochs": 20,
                    "id": f"{inp}_linear_wd0.01_ep20"})
        out.append({"input": inp, "head": "mlp256", "hidden": 256, "dropout": 0.5, "weight_decay": 1e-2, "epochs": 20,
                    "id": f"{inp}_mlp256_do0.5_wd0.01_ep20"})
    for inp in ("AT", "ATC"):
        out.append({"input": inp, "head": "attn", "hidden": 256, "dropout": 0.5, "weight_decay": 1e-2, "epochs": 20,
                    "id": f"{inp}_attn_do0.5_wd0.01_ep20"})
    assert len(out) == 50 and len({c["id"] for c in out}) == 50
    return out


def complexity(c, source="v3_joint"):
    return (INPUT_RANK[c["input"]], HEAD_RANK[c["head"]], c["epochs"], SOURCE_RANK.get(source, 9))


def choose(rows, key_b, key_a):
    """v3_joint rule (loto_v3.choose) with the extended simplicity order. rows need 'config', 'config_id', 'source'."""
    cx = lambda r: complexity(r["config"], r.get("source", "v3_joint"))  # noqa: E731
    uid = lambda r: (r.get("source", ""), r["config_id"])  # noqa: E731
    rows = sorted(rows, key=lambda r: (-r[key_b], -r[key_a], cx(r), uid(r)))
    best = rows[0][key_b]
    tied = [r for r in rows if r[key_b] >= best - TIE_EPS]
    best_auc = max(r[key_a] for r in tied)
    tied_auc = [r for r in tied if r[key_a] >= best_auc - TIE_EPS]
    chosen = sorted(tied_auc, key=lambda r: (cx(r), -r[key_b], -r[key_a], uid(r)))[0]
    strict_auc = max(tied, key=lambda r: (r[key_a], -HEAD_RANK[r["config"]["head"]], -INPUT_RANK[r["config"]["input"]]))
    return rows, tied, tied_auc, chosen, strict_auc


# ----------------------------------------------------------------------------------------------- data
def feature_dirs(tag, root=FEATURE_ROOT, suffix=""):
    out = []
    for ds, sha in DATASETS:
        d = Path(root) / f"{tag}_{sha}{suffix}"
        if not (d / "DONE.json").exists():
            raise FileNotFoundError(f"{d}: no DONE.json (extraction incomplete)")
        out.append((ds, d))
    return out


def source_strings(dirs):
    out = []
    for ds, d in dirs:
        fj = json.loads((d / "features.json").read_text())
        out.append(f"{d}/features.pt::{fj['data_path']}")
    return out


class Cells:
    """Cell vectors of one grid for the local rows; gathered batch-wise from the fp16 memmaps, L2-normalised per cell."""

    def __init__(self, arrs, src, pos):
        self.arrs, self.src, self.pos = arrs, src, pos
        self.k, self.dv = arrs[0].shape[1], arrs[0].shape[2]

    def gather(self, idx):
        import torch
        from torch.nn import functional as F

        idx = np.asarray(idx)
        out = np.empty((len(idx), self.k, self.dv), np.float32)
        s_i, p_i = self.src[idx], self.pos[idx]
        for s in np.unique(s_i):
            m = np.flatnonzero(s_i == s)
            p = p_i[m]
            o = np.argsort(p, kind="stable")
            out[m[o]] = np.asarray(self.arrs[s][p[o]], dtype=np.float32)
        return F.normalize(torch.from_numpy(out), dim=-1)


class Inputs:
    def __init__(self, pooled_A, ext, cells):
        import torch

        self.A, self.ext, self.cells = pooled_A, ext, cells
        self.XC = torch.cat([pooled_A, ext], 1)   # == loto_v3 input C layout [a, s_pos, s_neg]

    def pooled(self, c):
        return self.XC if c else self.A


def load_all(tag, root=FEATURE_ROOT, suffix="", local="pool", need_inputs=True):
    """Returns dict(df (all rows, v3_joint columns), zs, meta, local (positions in df), dl (df[local] reset), inp, y)."""
    import torch
    from torch.nn import functional as F

    from load_spatial import load_spatial
    from train import build_inputs

    dirs = feature_dirs(tag, root, suffix)
    df, _, zs, meta = L3.load_data(L3.parse_sources(source_strings(dirs)), need_inputs=False)
    keep = df.pool.to_numpy() if local == "pool" else np.ones(len(df), bool)
    local_idx = np.flatnonzero(keep)
    out = {"df": df, "zs": zs, "meta": meta, "local": local_idx, "tag": tag, "dirs": [str(d) for _, d in dirs]}
    out["dl"] = df.iloc[local_idx].reset_index(drop=True)
    for k, v in zs.items():
        out["dl"][f"score_{k}"] = v[local_idx]
    out["y"] = torch.tensor(out["dl"].label.clip(lower=0).to_numpy())
    pooled, ext, pair_ext = [], [], []
    srcs = df.source.to_numpy()
    offs = np.concatenate([[0], np.cumsum([int((srcs == k).sum()) for k in range(len(dirs))])])
    src_l = srcs[local_idx]
    pos_l = local_idx - offs[src_l]
    grids = {g: [] for g in ("grid2x2", "grid4x4")}
    for k, (ds, d) in enumerate(dirs):
        feat = load_spatial(d)
        assert list(df.sample_id[srcs == k]) == list(feat["sample_id"]), f"{d}: row order differs from df"
        i = F.normalize(feat["img_emb"].float(), dim=-1)
        t = F.normalize(feat["txt_emb"].float(), dim=-1)[feat["query_index"]]
        c = F.normalize(feat["counterpart_ext_emb"].float(), dim=-1)[feat["query_index"]]
        s_pos = feat["logit_scale_exp"] * (i * t).sum(1) + feat["logit_bias"]
        s_neg = feat["logit_scale_exp"] * (i * c).sum(1) + feat["logit_bias"]
        e = torch.stack([s_pos, s_neg], 1)
        if not torch.isfinite(e).all():
            raise ValueError(f"{d}: non-finite zero-shot logits with counterpart_ext")
        pair_ext.append(torch.softmax(e, 1)[:, 0].numpy())
        if need_inputs:
            sel = np.flatnonzero(src_l == k)
            rows_k = torch.from_numpy(pos_l[sel])
            pooled.append((sel, build_inputs(feat)[rows_k])); ext.append((sel, e[rows_k]))
            for g in grids:
                grids[g].append(feat[g])
    pe_all = np.concatenate(pair_ext)
    out["zs"]["zeroshot_pair_ext"] = pe_all
    out["dl"]["score_zeroshot_pair_ext"] = pe_all[local_idx]
    out["df"]["score_zeroshot_pair_ext"] = pe_all
    if not need_inputs:
        return out
    n_loc = len(local_idx)
    pa = torch.empty((n_loc, pooled[0][1].shape[1]))
    pe = torch.empty((n_loc, 2))
    for (sel, a_), (_, e_) in zip(pooled, ext):
        pa[torch.from_numpy(sel)] = a_; pe[torch.from_numpy(sel)] = e_
    cells = {g: Cells(grids[g], src_l, pos_l) for g in grids}
    out["inp"] = Inputs(pa, pe, cells)
    return out


# ----------------------------------------------------------------------------------------------- heads
def make_attn(dp, dv, k, d=256, heads=4, dropout=0.5):
    import torch
    from torch import nn

    class AttnCells(nn.Module):
        def __init__(s):
            super().__init__()
            s.pg, s.pc = nn.Linear(dp, d), nn.Linear(dv, d)
            s.pos = nn.Parameter(torch.randn(k + 1, d) * 0.02)
            s.q = nn.Parameter(torch.randn(1, 1, d) * 0.02)
            s.norm = nn.LayerNorm(d)
            s.attn = nn.MultiheadAttention(d, heads, dropout=0.0, batch_first=True)
            s.drop, s.out = nn.Dropout(dropout), nn.Linear(d, 1)

        def forward(s, p, c):
            tok = torch.cat([s.pg(p)[:, None], s.pc(c)], 1) + s.pos
            tok = s.norm(tok)
            o, _ = s.attn(s.q.expand(len(p), -1, -1), tok, tok, need_weights=False)
            return s.out(s.drop(o[:, 0]))

    return AttnCells()


def fit_predict_sp(cfg, inp, y, train_idx, pred_idx, chunk=2048):
    """General fitter (same recipe as loto_v3.fit_predict) for inputs with/without cells. train_idx/pred_idx: torch/np local rows."""
    import torch
    from torch.nn import functional as F

    from train import make_head, make_opt

    spec = INPUTS[cfg["input"]]
    cells = inp.cells[spec["grid"]] if spec["grid"] else None
    attn = cfg["head"] == "attn"
    hcfg = {"hidden": cfg["hidden"], "dropout": cfg["dropout"], "lr": FIXED["lr"], "weight_decay": cfg["weight_decay"]}
    torch.manual_seed(FIXED["seed"])
    gen = torch.Generator().manual_seed(FIXED["seed"])
    P = inp.pooled(spec["c"])
    dp = P.shape[1]
    if attn:
        model = make_attn(dp, cells.dv, cells.k, d=cfg["hidden"], dropout=cfg["dropout"])
    else:
        model = make_head("linear" if cfg["head"] == "linear" else "mlp", dp + (cells.k * cells.dv if cells else 0), hcfg)
    opt = make_opt(model, hcfg)
    train_idx = torch.as_tensor(train_idx)
    ytr = y[train_idx].float()
    n_pos = float(ytr.sum()); n_neg = float(len(ytr) - n_pos)
    if n_pos == 0 or n_neg == 0:
        raise ValueError("training rows need both classes")
    pos_weight = torch.tensor(n_neg / n_pos)
    yf = y.float()

    def fwd(b):
        p = P[b]
        if cells is None:
            return model(p)
        c = cells.gather(b.numpy() if hasattr(b, "numpy") else b)
        return model(p, c) if attn else model(torch.cat([p, c.flatten(1)], 1))

    losses = []
    for epoch in range(1, cfg["epochs"] + 1):
        model.train()
        total = 0.0
        perm = train_idx[torch.randperm(len(train_idx), generator=gen)]
        for b in perm.split(FIXED["batch_size"]):
            opt.zero_grad(set_to_none=True)
            loss = F.binary_cross_entropy_with_logits(fwd(b).flatten(), yf[b], pos_weight=pos_weight)
            loss.backward()
            opt.step()
            total += float(loss.detach()) * len(b)
        losses.append(total / len(train_idx))
    model.eval()
    pi = torch.as_tensor(pred_idx)
    with torch.no_grad():
        logits = torch.cat([fwd(pi[j:j + chunk]).flatten().float() for j in range(0, len(pi), chunk)]).numpy()
    return logits, model, {"pos_weight": float(pos_weight), "train_rows": int(len(train_idx)), "train_pos": int(n_pos),
                           "epoch_train_loss": losses, "snapshots": {}}


def fit_any(cfg, inp, y, train_idx, pred_idx, snapshot_epochs=()):
    """G/GC: exactly loto_v3.fit_predict (ep5 snapshots supported); others: fit_predict_sp."""
    import torch

    spec = INPUTS[cfg["input"]]
    if spec["grid"] is None and cfg["head"] != "attn":
        return L3.fit_predict(cfg, inp.pooled(spec["c"]), y, torch.as_tensor(train_idx), torch.as_tensor(pred_idx),
                              snapshot_epochs=snapshot_epochs)
    return fit_predict_sp(cfg, inp, y, train_idx, pred_idx)


def macro(vals, smoke=False):
    v = np.asarray(list(vals), float)
    return float(np.nanmean(v)) if smoke and np.isfinite(v).any() else float(np.mean(v))
