"""Strict-threshold sensitivity re-read of open_v2_loto OOF (copy of ../strict.py with other RUNS). Not pre-registered."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
E = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(E.parent))  # model/
from common import best_threshold, balanced_accuracy, auroc
from evaluate import fit_binned

RUNS_OLD = {"v3_joint": (E / "v3_joint", "A_mlp256_do0.5_wd0.01_ep20"),
        "spatial_base": (E / "spatial_loto/runs/siglip-base-p16-384", "S4_mlp256_do0.5_wd0.01_ep20"),
        "spatial_so400m_M2": (E / "spatial_loto/runs/siglip-so400m-p14-384", "GC_mlp64_do0.5_wd0.01_ep20")}


RUNS = {"open_v2_selected": (E / "open_v2_loto", "C_mlp256_do0.5_wd0.01_ep20"),
        "open_v2_A_mlp256": (E / "open_v2_loto", "A_mlp256_do0.5_wd0.01_ep20")}


def load(d, cid):
    idx = pd.read_parquet(d / "pred_index.parquet")
    assert not idx.split.eq("test_heldout_task").any()
    recs = {}
    for l in (d / "oof_results.jsonl").read_text().splitlines():
        if l.strip():
            r = json.loads(l)
            if r["config_id"] == cid: recs[r["task_id"]] = r
    s = np.full(len(idx), np.nan); task = idx.task_id.to_numpy()
    for t in np.unique(task):
        sel = np.flatnonzero(task == t); a = np.load(d / "oof_preds" / recs[int(t)]["oof_file"]); assert len(a) == len(sel); s[sel] = a
    assert np.isfinite(s).all()
    return idx, s


def score(y, s, task, strict):
    per = {}
    if not strict:
        thr, _ = best_threshold(y, s)
    for t in sorted(np.unique(task)):
        m = task == t
        th = best_threshold(y[~m], s[~m])[0] if strict else thr
        per[int(t)] = balanced_accuracy(y[m], s[m] >= th)
    return per


def elapsed_scores(g):
    y, task = g.label.to_numpy(), g.task_id.to_numpy(); tn = g.t_norm.to_numpy(); tgt = (g.role == "target").to_numpy()
    oof = np.full(len(g), np.nan)
    for t in sorted(np.unique(task)):
        fitm = (task != t) & tgt; lookup, _ = fit_binned(tn[fitm], y[fitm]); oof[task == t] = lookup(tn[task == t])
    return oof


out = {}
for name, (d, cid) in RUNS.items():
    idx, s = load(d, cid); u = idx.usable.to_numpy(); iu = idx[u].reset_index(drop=True); su = s[u]
    res = {}
    for p in sorted(iu.predicate.unique()):
        m = (iu.predicate == p).to_numpy(); g = iu[m]; y = g.label.to_numpy().astype(int); task = g.task_id.to_numpy()
        el = elapsed_scores(g)
        r = {}
        for mode in ("pooled", "strict"):
            pm = score(y, su[m], task, mode == "strict"); pe = score(y, el, task, mode == "strict")
            ahead = sum(pm[t] > pe[t] for t in pm); need = math.ceil(0.8 * len(pm))
            gap = float(np.mean(list(pm.values())) - np.mean(list(pe.values())))
            r[mode] = {"model": float(np.mean(list(pm.values()))), "elapsed": float(np.mean(list(pe.values()))), "gap": gap,
                       "ahead": int(ahead), "folds": len(pm), "need": need, "verified": bool(gap >= 0.05 and ahead >= need),
                       "per_fold": {t: [pm[t], pe[t]] for t in pm}}
        r["auroc_mean_fold"] = float(np.mean([auroc(y[task == t], su[m][task == t]) for t in np.unique(task)]))
        res[p] = r
    out[name] = {"config": cid, "predicates": res}
(Path(__file__).parent / "results_open_v2.json").write_text(json.dumps(out, indent=1))
for n, o in out.items():
    for p, r in o["predicates"].items():
        a, b = r["pooled"], r["strict"]
        print(f"{n:18s} {p:10s} model {a['model']:.3f}->{b['model']:.3f}  elapsed {a['elapsed']:.3f}->{b['elapsed']:.3f}  gap {a['gap']:+.3f}->{b['gap']:+.3f}  ahead {a['ahead']}/{a['folds']}->{b['ahead']}/{b['folds']} need {b['need']}  verified {a['verified']}->{b['verified']}  AUROC {r['auroc_mean_fold']:.3f}")
