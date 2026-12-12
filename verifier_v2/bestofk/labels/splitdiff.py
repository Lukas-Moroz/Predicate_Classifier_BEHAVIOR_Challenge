import glob
from pathlib import Path
import pandas as pd
V = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2")
new = pd.concat([pd.read_parquet(f, columns=["task_id", "episode_id", "split"]).drop_duplicates()
                 for f in glob.glob(str(V / "bestofk/labels/built/task*/samples.parquet"))])
for d in ("train_sets/open_v2", "train_sets/inside_v2", "train_sets/toggled_v1", "data_relational/ontop_v2",
          "data_state", "data", "data_relational", "all_tasks_checkpoint_20261203/pool"):
    p = V / d / "samples.parquet"
    if not p.exists():
        continue
    k = pd.read_parquet(p, columns=["task_id", "episode_id", "split"]).drop_duplicates()
    ov = new.merge(k, on=["task_id", "episode_id"], suffixes=("_new", "_known"))
    bad = ov[ov.split_new != ov.split_known]
    print(d, "shared", len(ov), "conflicts", len(bad))
    if len(bad):
        print(pd.crosstab(bad.split_new, bad.split_known))
        print(bad.groupby("task_id").size().to_dict())
# how does the builder assign splits? episodes per split in new tables
print(new.groupby("split").size())
