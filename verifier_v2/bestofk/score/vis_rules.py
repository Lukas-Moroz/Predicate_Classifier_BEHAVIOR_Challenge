import sys, glob, pandas as pd, numpy as np
f = sorted(glob.glob(f"{sys.argv[1]}/visibility_[0-9]*[0-9].parquet"))[-1]
d = pd.read_parquet(f)
d = d[~d.run.str.startswith("clearing")]
rows = []
for (run, ep, atom), g in d.groupby(["run", "episode", "atom"], sort=False):
    g = g.sort_values("frame_idx")
    v, tr = g.visible.to_numpy(), g.truth.to_numpy()
    vi = np.flatnonzero(v)
    rec = dict(task=g.task.iloc[0], atom=atom, end=int(tr[-1]))
    for k in (1, 3, 10):
        last = tr[-k:]
        rec[f"lastK{k}_maj"] = int(last.mean() > 0.5)
        rec[f"lastvisK{k}_maj"] = int(tr[vi[-k:]].mean() > 0.5) if len(vi) else 0  # never visible -> not satisfied
        rec[f"prereg{k}"] = int(tr[-k:][v[-k:]].mean() > 0.5) if v[-k:].any() else 0  # unseen in window -> 0
    rows.append(rec)
r = pd.DataFrame(rows)
cols = [c for c in r.columns if c not in ("task", "atom", "end")]
print("fraction of atom-episodes where an ORACLE classifier (simulator truth on the frames the rule reads) gets the end state right")
print(pd.DataFrame({c: r.groupby("task").apply(lambda g: (g[c] == g.end).mean()) for c in cols}).round(3).T.to_string())
print("\n same, only atoms TRUE at end (recall of the rule):")
t = r[r.end == 1]
print(pd.DataFrame({c: t.groupby("task").apply(lambda g: (g[c] == 1).mean()) for c in cols}).round(3).T.to_string())
