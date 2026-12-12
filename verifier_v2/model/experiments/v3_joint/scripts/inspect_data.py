"""Read-only inspection of the v3 sources (columns, splits, tasks, flags, labels)."""
import sys
import pandas as pd
import numpy as np
V2 = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2"
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
for ts in sys.argv[1:] or ["open_hard", "inside_v1", "inside_v2", "toggled_v1"]:
    s = pd.read_parquet(f"{V2}/train_sets/{ts}/samples.parquet")
    e = pd.read_parquet(f"{V2}/train_sets/{ts}/samples_extra.parquet")
    print("=" * 30, ts, s.shape, e.shape)
    print("samples cols:", list(s.columns))
    print("extra cols:", list(e.columns))
    print(s.head(2).T)
    print(e.head(2).T)
    print("predicate:", s.predicate.value_counts().to_dict())
    print(pd.crosstab([s.split, s.task_id], s.label))
    fl = s["flags"].str.split(",").explode().value_counts(dropna=False)
    print("flags:", fl.to_dict())
