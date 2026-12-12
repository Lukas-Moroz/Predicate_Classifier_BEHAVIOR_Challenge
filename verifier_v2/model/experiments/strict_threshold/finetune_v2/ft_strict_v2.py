"""Copy of ../ft_strict.py incl. all 6 candidates (lr3e-5 now complete). Sensitivity re-read, not pre-registered."""
"""Strict-threshold re-read of the finetune report (4 task-grouped folds): threshold for fold k chosen on the other
folds' rows (common.best_threshold), applied to fold k; mean task bacc. Same assembly as ft.py cmd_report."""
import json, sys
from pathlib import Path
import numpy as np
FT = Path(__file__).resolve().parents[2] / "finetune"
sys.path.insert(0, str(FT)); sys.path.insert(0, str(FT.parents[2]))
import ft, ftlib as F
from common import best_threshold, balanced_accuracy
from evaluate import fit_binned

df, _, meta, ex = F.load_table()
assert not df.split.eq("test_heldout_task")[df.pool].any() if "pool" in df else True
pm, sub = ft.checked_plan(df)
folds = {int(t): f for t, f in pm["folds"].items()}
pos = {int(r): i for i, r in enumerate(sub.row.to_numpy())}
y, task = sub.label.to_numpy(), sub.task_id.to_numpy(); fold = np.array([folds[int(t)] for t in task])
def assemble(parts):
    s = np.full(len(sub), np.nan)
    for rows, lg in parts:
        ii = [i for i, r in enumerate(rows) if int(r) in pos]; s[[pos[int(rows[i])] for i in ii]] = lg[ii]
    return s
M = {}
for name in ("b1", "b2"):
    M[name] = assemble([(np.load(FT/"runs/baseline"/f"fold{k}"/"test_rows.npy"), np.load(FT/"runs/baseline"/f"fold{k}"/f"{name}_logits.npy")) for k in range(F.N_FOLDS)])
for lr in ("1e-5", "3e-5"):
    for ep in (1, 2, 3):
        M[f"ft_lr{lr}_ep{ep}"] = assemble([(np.load(FT/f"runs/main/last4_lr{lr}"/f"fold{k}"/"test_rows.npy"), np.load(FT/f"runs/main/last4_lr{lr}"/f"fold{k}"/f"logits_ep{ep}.npy")) for k in range(F.N_FOLDS)])
full = df[df.pool & df.usable].copy(); full["fold"] = full.task_id.map(folds)
el = np.full(len(sub), np.nan)
for k in range(F.N_FOLDS):
    fm = ((full.fold != k) & (full.role == "target")).to_numpy(); lookup, _ = fit_binned(full.t_norm.to_numpy()[fm], full.label.to_numpy()[fm])
    mk = (sub.fold == k).to_numpy(); el[mk] = lookup(sub.t_norm.to_numpy()[mk])
M["elapsed_time_norm"] = el
out = {}
for n, s in M.items():
    assert np.isfinite(s).all()
    r = {}
    for mode in ("pooled", "strict"):
        thr0 = best_threshold(y, s)[0]; per = {}
        for k in range(F.N_FOLDS):
            th = best_threshold(y[fold != k], s[fold != k])[0] if mode == "strict" else thr0
            for t in np.unique(task[fold == k]):
                m = task == t; per[int(t)] = balanced_accuracy(y[m], s[m] >= th)
        r[mode] = {"mean_task_bacc": float(np.mean(list(per.values()))), "per_task": per}
    out[n] = r
    print(f"{n:18s} pooled {r['pooled']['mean_task_bacc']:.3f}  strict {r['strict']['mean_task_bacc']:.3f}")
d = np.array([out["ft_lr1e-5_ep1"]["strict"]["per_task"][t] - out["b2"]["strict"]["per_task"][t] for t in sorted(out["b2"]["strict"]["per_task"])])
print("strict ft-b2 mean", round(d.mean(), 3), "tasks ahead", int((d > 0).sum()), "/", len(d), "CI", ft.boot_ci(d))
out["strict_ft_minus_b2"] = {"mean": float(d.mean()), "tasks_ahead": int((d > 0).sum()), "n_tasks": len(d), "ci95": ft.boot_ci(d)}
(Path(__file__).parent / "results_finetune_v2.json").write_text(json.dumps(out, indent=1))
