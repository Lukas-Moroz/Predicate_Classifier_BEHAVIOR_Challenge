"""Frozen full-pool (oracle) calibration choice applied to rollout logits (exploratory; PROTOCOL.md 'Rollouts')."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import sys; sys.path.insert(0, "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/calibration"); import calib as C
HERE = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/calibration"); OUT = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval")
res = json.loads((HERE / "results_oracle.json").read_text())
d = pd.read_parquet(C.V2 / "rollout_eval/scores/oracle_v2_v3joint_thrv2/per_frame.parquet")
n_all = len(d)
d = d[d.logit.notna()].reset_index(drop=True)   # frames without a crop/logit carry no score; calibration uses scored frames only
print("rows", n_all, "scored", len(d))
d["s"] = d.logit
cal = C.calibrate(d, ["run", "episode", "atom_key"], "step")
rows = []
for p, R in res["predicates"].items():
    ch = R["full_pool_choice"]; m = (d.predicate == p).to_numpy()
    if not m.any(): continue
    s = cal[ch["method"]].to_numpy(); pred_cal = s >= ch["threshold"]
    for task, g in d[m].groupby("task_name"):
        ix = g.index.to_numpy(); vis = g.visible_scored.to_numpy(); y = g.label.to_numpy() == 1
        neg = vis & ~y; pos = vis & y
        rows.append({"predicate": p, "task": task, "method": ch["method"], "thr": round(ch["threshold"], 3),
                     "vis_neg_frames": int(neg.sum()), "FPR_thr_v2_global": round(float(g.pred.to_numpy()[neg].mean()), 3),
                     "FPR_calibrated": round(float(pred_cal[ix][neg].mean()), 3),
                     "pos_frames": int(pos.sum()), "TP_thr_v2": int(g.pred.to_numpy()[pos].sum()), "TP_calibrated": int(pred_cal[ix][pos].sum()),
                     "AUROC_raw": round(float(C.auroc(y[vis], g.logit.to_numpy()[vis])), 3) if pos.any() else None,
                     "AUROC_calibrated": round(float(C.auroc(y[vis], s[ix][vis])), 3) if pos.any() else None})
t = pd.DataFrame(rows); print(t.to_string(index=False))
t.to_csv(OUT / "calib_check_oracle_v2.csv", index=False)
(OUT / "calib_check_oracle_v2.md").write_text(t.to_markdown(index=False) if hasattr(t, "to_markdown") else t.to_string(index=False))
