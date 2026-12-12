"""Reuse stage-B depth results computed on candidates v1 (filter in_frac>=0.3 only) for the identical rows of candidates v2
(filter relaxed with the clipped-area rule); write the rows that still need depth to work/candidates_v2_new.parquet
(original v2 index preserved). Usage: carry_depth.py"""
import glob
import numpy as np
import pandas as pd
K = ["task_id", "episode_id", "frame_in_episode", "obj"]
c1 = pd.read_parquet("work/candidates_v1.parquet")
c2 = pd.read_parquet("work/candidates_v2.parquet")
d1 = pd.concat([pd.read_parquet(p) for p in sorted(glob.glob("work/depth_v1/depth_task*.parquet"))]).set_index("cand_index")
j1 = c1.join(d1, how="inner")
m = c2.reset_index().merge(j1[K + ["raw_x0", "raw_y0", "n_hit", "frac_consistent", "frac_near_any", "frac_near_far", "frac_beyond"]],
                           on=K, how="left", suffixes=("", "_v1"))
have = m.n_hit.notna() | m.raw_x0_v1.notna()
assert np.allclose(m.loc[have, "raw_x0"], m.loc[have, "raw_x0_v1"]) and np.allclose(m.loc[have, "raw_y0"], m.loc[have, "raw_y0_v1"])
carried = m.loc[have, ["index", "n_hit", "frac_consistent", "frac_near_any", "frac_near_far", "frac_beyond"]].rename(columns={"index": "cand_index"})
carried.to_parquet("work/depth_task_carried.parquet")
new = c2.loc[~have.values]
new.to_parquet("work/candidates_v2_new.parquet")
print("v2", len(c2), "carried", len(carried), "new", len(new))
print(new.groupby("task_id").episode_id.nunique())
