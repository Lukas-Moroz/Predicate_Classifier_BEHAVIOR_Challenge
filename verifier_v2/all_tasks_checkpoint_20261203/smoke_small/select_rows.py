"""Take two rows per class from each available task/predicate for a CPU smoke."""
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[1]
pool = root / "pool"
dest = root / "smoke_small"
rows = pd.read_parquet(
    pool / "samples.parquet", filters=[("task_id", "in", [70, 80]), ("split", "=", "train")],
)
rows = rows[rows.label.isin([0, 1]) & rows.predicate.isin(["open", "inside"]) & ~rows["flags"].str.contains(r"\b(?:not_visible|near_occluder)\b")]
rows = rows.groupby(["task_id", "predicate", "label"], sort=False).head(1)
rows.to_parquet(dest / "samples.parquet", index=False)
extra = pd.read_parquet(pool / "samples_extra.parquet")
extra[extra.sample_id.isin(rows.sample_id)].to_parquet(dest / "samples_extra.parquet", index=False)
print(f"Smoke input has {len(rows)} rows from {rows.task_id.nunique()} development tasks")
