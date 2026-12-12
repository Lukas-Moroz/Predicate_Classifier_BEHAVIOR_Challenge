"""Post-assembly checks for coverage/open_v3: every episode present in train_sets/open_v2 kept its split; held-out tasks are
only test_heldout_task; no -1 labels; prints per-task episode counts and the label agreement with open_v2_truth on shared
sample_ids (should be ~1.0; same raw rule)."""
import pandas as pd
from tasks_config import HERE, HELDOUT_NEW
V = HERE.parents[1]
s = pd.read_parquet(HERE / "work/samples_v3.parquet")
o = pd.read_parquet(V / "train_sets/open_v2_truth/samples.parquet", columns=["sample_id", "task_id", "episode_id", "split", "label"])
ke = o[["task_id", "episode_id", "split"]].drop_duplicates().merge(s[["task_id", "episode_id", "split"]].drop_duplicates(),
                                                                    on=["task_id", "episode_id"], how="inner", suffixes=("_v2", "_v3"))
assert (ke.split_v2 == ke.split_v3).all(), ke[ke.split_v2 != ke.split_v3]
assert not ((s.task_id.isin(HELDOUT_NEW)) & (s.split != "test_heldout_task")).any()
assert not ((~s.task_id.isin(HELDOUT_NEW)) & (s.split == "test_heldout_task")).any()
assert (s.label != -1).all()
m = s.merge(o, on="sample_id", suffixes=("", "_v2"))
print("shared episodes", len(ke), "shared rows", len(m), "label agreement vs open_v2_truth", float((m.label == m.label_v2).mean()) if len(m) else None)
print(s.groupby(["task_id", "split"]).episode_id.nunique().unstack(fill_value=0).to_string())
print(s.groupby("split").label.value_counts().unstack().to_string())
