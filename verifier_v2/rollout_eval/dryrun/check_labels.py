import json, pandas as pd, numpy as np
from pathlib import Path
T = Path("dryrun/tables/oracle_v2_dry")
d = pd.read_parquet(T/"samples.parquet").merge(pd.read_parquet(T/"samples_extra.parquet")[["sample_id","run","episode","step","atom_key"]], on="sample_id")
R = Path("../rollout/runs"); rng = np.random.default_rng(0); bad = n = 0
for (run, ep), g in d.groupby(["run","episode"]):
    truth = {}
    for line in open(R/run/"shadow"/ep/"steps.jsonl"):
        r = json.loads(line); truth[r["t"]] = r["pred"]
    for row in g.sample(min(6, len(g)), random_state=1).itertuples():
        v = truth[row.step].get(row.atom_key); v = -1 if v is None else int(v)
        n += 1; bad += v != row.label
        if v != row.label: print("MISMATCH", run, ep, row.step, row.atom_key, row.label, v)
    pos = g[g.label == 1]
    if len(pos): r = pos.iloc[0]; print(run, ep, "first pos step", r.step, "truth", truth[r.step].get(r.atom_key))
print(f"checked {n} rows, mismatches {bad}; rows {len(d)}; per run:", d.groupby('run').size().to_dict())
