"""Copy of calibration/rollout_check.py (frozen choice), reading oracle_v2 per_frame; writes only to scratch. Also per-run breakdown."""
import json, sys
from pathlib import Path
EXP = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/calibration")
sys.path.insert(0, str(EXP))
import numpy as np, pandas as pd
import calib as C
OUT = Path(sys.argv[1]); NAME = sys.argv[2]
res = json.loads((EXP / "results_oracle.json").read_text())
d = pd.read_parquet(C.V2 / f"rollout_eval/scores/{NAME}/per_frame.parquet")
n_all = len(d); d = d[d.logit.notna()].reset_index(drop=True)
print("rows", n_all, "scored", len(d)); d["s"] = d.logit
cal = C.calibrate(d, ["run", "episode", "atom_key"], "step")
rows = []
for p, R in res["predicates"].items():
    ch = R["full_pool_choice"]; m = (d.predicate == p).to_numpy()
    if not m.any(): continue
    s = cal[ch["method"]].to_numpy(); pred_cal = s >= ch["threshold"]
    for key, g in list(d[m].groupby("task_name")) + [((t, r), gg) for (t, r), gg in d[m].groupby(["task_name", "run"])]:
        ix = g.index.to_numpy(); vis = g.visible_scored.to_numpy(); y = g.label.to_numpy() == 1
        neg = vis & ~y; pos = vis & y
        rows.append({"predicate": p, "group": str(key), "method": ch["method"], "thr": round(ch["threshold"], 3),
                     "vis_neg": int(neg.sum()), "FPR_v2": round(float(g.pred.to_numpy()[neg].mean()), 3),
                     "FPR_cal": round(float(pred_cal[ix][neg].mean()), 3), "pos": int(pos.sum()),
                     "TP_v2": int(g.pred.to_numpy()[pos].sum()), "TP_cal": int(pred_cal[ix][pos].sum()),
                     "AUROC_raw": round(float(C.auroc(y[vis], g.logit.to_numpy()[vis])), 3) if pos.any() and neg.any() else None,
                     "AUROC_cal": round(float(C.auroc(y[vis], s[ix][vis])), 3) if pos.any() and neg.any() else None})
t = pd.DataFrame(rows); print(t.to_string(index=False)); t.to_csv(OUT / f"calcheck_{NAME}.csv", index=False)
