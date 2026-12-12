"""Read-only: INSIDE label vs flags vs geometry; OPEN flag separators; TOGGLED args; episode overlap across sources."""
import pandas as pd, numpy as np
V2 = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2"
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 200)
def load(ts):
    s = pd.read_parquet(f"{V2}/train_sets/{ts}/samples.parquet")
    e = pd.read_parquet(f"{V2}/train_sets/{ts}/samples_extra.parquet")
    return s.merge(e, on="sample_id", how="left", suffixes=("", "_x"))
o = load("open_hard")
print("OPEN flags values:", o["flags"].value_counts().to_dict())
print("OPEN role:", o.role.value_counts().to_dict())
for ts in ["inside_v1", "inside_v2"]:
    d = load(ts)
    print("=" * 20, ts)
    d["msign"] = np.sign(d.cavity_margin_m)
    print(pd.crosstab(d["flags"], [d.label]))
    print(pd.crosstab(d["flags"], [d.label_geometry]))
    print("label vs label_geometry\n", pd.crosstab(d.label, d.label_geometry))
    print("label_geometry vs margin>0\n", pd.crosstab(d.label_geometry, d.cavity_margin_m > 0))
    print("margin NaN:", d.cavity_margin_m.isna().sum(), "label_geometry NaN:", d.label_geometry.isna().sum())
    print("visible vs not_visible flag\n", pd.crosstab(d.visible, d["flags"].str.contains("not_visible")))
    bu = d[d["flags"].str.contains("boundary_uncertain")]
    print("boundary_uncertain: margin describe\n", bu.cavity_margin_m.describe(), "\n", pd.crosstab(bu.label, bu.cavity_margin_m > 0))
    rh = d[d["flags"].str.contains("relabeled_hard")]
    print("relabeled_hard rows:\n", rh[["sample_id", "label", "label_geometry", "cavity_margin_m", "base_aabb_margin_m", "split", "task_id"]].head(20))
    print("role:", d.role.value_counts().to_dict(), "args per task:", d.groupby("task_id").args.nunique().to_dict())
    print("frames per (episode,args) median:", d.groupby(["task_id", "episode_id", "args"]).size().median())
    print("frame spacing:", d.sort_values(["episode_id","args","frame"]).groupby(["episode_id","args"]).frame.diff().value_counts().head(5).to_dict())
    lab = d[(d.label >= 0)]
    print("labelled not-not_visible margins at boundary (|m|<0.02):", ((lab.cavity_margin_m.abs() < 0.02)).sum())
t = load("toggled_v1")
print("TOGGLED args per task:", t.groupby("task_id").args.unique().to_dict())
# episode/split consistency across sources for shared tasks
iv = load("inside_v2")
for name, d in [("open", o), ("inside_v2", iv), ("toggled", t)]:
    d["src"] = name
al = pd.concat([o[["src","task_id","episode_id","split","raw_episode_id"]], iv[["src","task_id","episode_id","split","raw_episode_id"]], t[["src","task_id","episode_id","split","raw_episode_id"]]])
g = al.drop_duplicates().groupby(["task_id","episode_id"]).agg(srcs=("src", lambda x: ",".join(sorted(set(x)))), splits=("split", lambda x: ",".join(sorted(set(x)))), raws=("raw_episode_id", lambda x: ",".join(map(str, sorted(set(x))))))
multi = g[g.srcs.str.contains(",")]
print("episodes in >1 source:", len(multi)); print(multi[multi.splits.str.contains(",")])
print(multi.head(30))
print("raw ids consistent:", (~multi.raws.str.contains(",")).all())
