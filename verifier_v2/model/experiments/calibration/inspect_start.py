"""Assumption check for (b): what does the start of each pool sequence look like? (data property, no model scores)"""
import numpy as np, pandas as pd, json
V3 = "../v3_joint"
idx = pd.read_parquet(f"{V3}/pred_index.parquet")
key = ["source", "task_id", "episode_id", "args", "predicate"]
idx = idx.sort_values(key + ["frame"])
out = {}
for p, g in idx.groupby("predicate"):
    r = {"sequences": int(g.groupby(key).ngroups), "rows": len(g)}
    first = g.groupby(key).frame.min(); emax = g.groupby(key).frame.max()
    r["first_frame_median"] = float(first.median()); r["first_frame_over_last_median"] = float((first / emax).median())
    r["t_norm_first_median"] = float(g.groupby(key).t_norm.min().median())
    for K in (1, 3, 5, 10, 20):
        h = g.groupby(key).head(K)
        tr = h.assign(t=h.truth_sim.clip(lower=0)).groupby(key).t.max()
        r[f"frac_seq_firstK_truth_all0_K{K}"] = float((tr == 0).mean())
    r["frac_seq_ever_true"] = float((g.groupby(key).truth_sim.max() == 1).mean())
    r["frame_gap_median"] = float(g.groupby(key).frame.diff().median())
    out[p] = r
print(json.dumps(out, indent=1))
json.dump(out, open("start_check.json", "w"), indent=1)
