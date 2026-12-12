"""Read-only audit: per-fold BA of spatial LOTO configs with thresholds (a) pooled OOF incl. test task (published rule),
(b) argmax pooled BA on OTHER tasks, (c) argmax mean per-task BA on OTHER tasks (calibration PROTOCOL rule).
Compared to published elapsed-time per-fold BA. Writes nothing; prints JSON + table."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
E = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments")

def bacc(y, p):
    return 0.5 * ((p & y).sum() / y.sum() + (~p & ~y).sum() / (~y).sum())

def curve(y, s, c):
    pos, neg = np.sort(s[y]), np.sort(s[~y])
    return ((1 - np.searchsorted(pos, c, "left") / len(pos)) + np.searchsorted(neg, c, "left") / len(neg)) / 2

def cands(s): return np.unique(np.concatenate([np.quantile(s, np.linspace(0, 1, 2001)), [np.inf]]))

def evaluate(idx, d, cid, pred, folds):
    tk = idx.task_id.to_numpy(); s = np.full(len(idx), np.nan)
    for t in np.unique(tk):
        m = np.flatnonzero(tk == t); a = np.load(d / f"{cid}__task{t}.npy"); assert len(a) == len(m); s[m] = a
    f = (idx.predicate == pred).to_numpy() & idx.usable.to_numpy().astype(bool)
    y = idx.label.to_numpy()[f] == 1; s = s[f]; tk = tk[f]
    out = {}
    c_all = cands(s); thr_pool = c_all[int(np.argmax(curve(y, s, c_all)))]
    for t in folds:
        te = tk == t; o = ~te
        c = cands(s[o])
        tb = c[int(np.argmax(curve(y[o], s[o], c)))]
        mc = np.mean([curve(y[o & (tk == u)], s[o & (tk == u)], c) for u in np.unique(tk[o])
                      if 0 < y[o & (tk == u)].sum() < (o & (tk == u)).sum()], 0)
        tm = c[int(np.argmax(mc))]
        out[int(t)] = {"pooled_incl": bacc(y[te], s[te] >= thr_pool), "pooled_excl": bacc(y[te], s[te] >= tb),
                       "macro_excl": bacc(y[te], s[te] >= tm)}
    return out

rows = []
for tag, rd in [("v3_joint", E / "v3_joint"), ("base", E / "spatial_loto/runs/siglip-base-p16-384"),
                ("so400m", E / "spatial_loto/runs/siglip-so400m-p14-384")]:
    sel = json.loads((rd / "selection.json").read_text())
    idx = pd.read_parquet(rd / "pred_index.parquet")
    assert "split" not in idx or not idx.split.eq("test_heldout_task").any()
    cids = {sel["selected"]["config_id"]: "selected"}
    for fam, c in sel.get("family_best", {}).items(): cids.setdefault(c, f"family {fam}")
    for cid, role in cids.items():
        for p, vvp in sel["visually_verified"].items() if role == "selected" else []:
            pass
        for p in sorted(sel["folds_by_predicate"]):
            folds = [int(x) for x in sel["folds_by_predicate"][p]]
            el = sel["baselines_loto"][p]["elapsed_time_norm"]["per_fold"]
            r = evaluate(idx, rd / "oof_preds", cid, p, folds)
            row = {"src": tag, "cid": cid, "role": role, "pred": p, "n": len(folds), "need": math.ceil(0.8 * len(folds)),
                   "elapsed": float(np.mean([el[str(t)]["bacc"] for t in folds]))}
            for k in ("pooled_incl", "pooled_excl", "macro_excl"):
                m = float(np.mean([r[t][k] for t in folds])); ah = sum(r[t][k] > el[str(t)]["bacc"] for t in folds)
                row[k] = m; row[k + "_ahead"] = int(ah); row[k + "_ok"] = bool(m - row["elapsed"] >= 0.05 and ah >= row["need"])
            row["per_fold"] = {t: {**{k: round(v, 3) for k, v in r[t].items()}, "elapsed": round(el[str(t)]["bacc"], 3)} for t in folds}
            rows.append(row)
print(json.dumps(rows))
