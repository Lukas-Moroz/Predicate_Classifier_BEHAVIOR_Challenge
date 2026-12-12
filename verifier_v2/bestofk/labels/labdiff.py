import pandas as pd
from pathlib import Path
V = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2")
for line in (V / "all_tasks_checkpoint_20261203/components.tsv").read_text().splitlines():
    if line.startswith("inside"):
        print("TRUTH_COLUMN", line.split("\t")[-1])
d = V / "bestofk/labels/built/task1"
s = pd.read_parquet(d / "samples.parquet"); x = pd.read_parquet(d / "samples_extra.parquet")
m = s.merge(x, on="sample_id")
print(pd.crosstab(m.label, m.label_geometry.fillna(-9), dropna=False))
print(m[m.label != m.label_geometry.fillna(-1)][["flags", "visible", "frame_in_episode", "label", "label_geometry"]].head(10))
print(m["flags"].value_counts().head(10))
r = pd.read_parquet(V / "train_sets/inside_v2_truth/samples.parquet"); rx = pd.read_parquet(V / "train_sets/inside_v2_truth/samples_extra.parquet")
rm = r.merge(rx, on="sample_id")
print("REF", pd.crosstab(rm.label, rm.label_geometry.fillna(-9)))
print("REF flags", rm["flags"].value_counts().head(8))
