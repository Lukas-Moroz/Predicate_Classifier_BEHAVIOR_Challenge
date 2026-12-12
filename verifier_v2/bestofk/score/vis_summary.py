import sys, glob, pandas as pd, numpy as np
f = sorted(glob.glob(f"{sys.argv[1]}/visibility_*.parquet"))[-1]
d = pd.read_parquet(f)
d = d[~d.run.str.startswith("clearing")]
rows = []
for (run, ep, atom), g in d.groupby(["run", "episode", "atom"], sort=False):
    g = g.sort_values("frame_idx")
    v, tr, t = g.visible.to_numpy(), g.truth.to_numpy(), g.t.to_numpy()
    n = len(g)
    vi = np.flatnonzero(v)
    last_vis = vi[-1] if len(vi) else -1
    rows.append(dict(task=g.task.iloc[0], run=run, ep=ep, atom=atom, pred=g.pred.iloc[0], n=n,
                     vis_last10=int(v[-10:].sum()), vis_first10=int(v[:10].sum()), any_vis=len(vi) > 0,
                     sec_since_vis=(t[-1] - t[last_vis]) / 30 if len(vi) else np.nan,
                     truth_end=int(tr[-1]), truth_at_lastvis=int(tr[last_vis]) if len(vi) else -9,
                     # last-10-visible-frames majority of TRUTH (what an oracle classifier would see)
                     truth_lastvis10=int(tr[vi[-10:]].mean() > 0.5) if len(vi) else -9,
                     vis_frac=v.mean()))
r = pd.DataFrame(rows)
r.to_parquet(f.replace(".parquet", "_atoms.parquet"), index=False)
pd.set_option("display.width", 220)
print("source", f, "episodes", r.groupby(["run", "ep"]).ngroups, "atom-episodes", len(r))
agg = r.groupby(["task", "pred"]).agg(
    n=("atom", "size"), end_true=("truth_end", "mean"),
    vis_in_last10=("vis_last10", lambda s: (s > 0).mean()), vis_majority_last10=("vis_last10", lambda s: (s >= 6).mean()),
    vis_in_first10=("vis_first10", lambda s: (s > 0).mean()), ever_vis=("any_vis", "mean"),
    med_sec_since_vis=("sec_since_vis", "median"), vis_frac=("vis_frac", "mean"))
print(agg.round(3).to_string())
ok = r[r.any_vis]
print("\nlast-seen rule validity (oracle): truth over the last 10 VISIBLE frames == truth at episode end")
print(ok.assign(match=ok.truth_lastvis10 == ok.truth_end).groupby(["task", "pred"]).match.agg(["mean", "size"]).round(3).to_string())
print("\nby end truth (inside only): visible in last 10")
i = r[r.pred == "inside"]
print(i.groupby(["task", "truth_end"]).vis_last10.apply(lambda s: (s > 0).mean()).round(3).to_string())
print("\nsec since last visible, quantiles (inside):")
print(i.groupby("task").sec_since_vis.quantile([.25, .5, .75, .9]).unstack().round(1).to_string())
