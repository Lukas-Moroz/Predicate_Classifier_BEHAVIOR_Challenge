"""Validate training media and compare checkpoint coverage with the task inventory."""
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent
verifier = root.parent
pool = root / "pool"
assert (pool / "READY").is_file()
rows = pd.read_parquet(
    pool / "samples.parquet", columns=["task_id", "predicate", "split", "label", "episode_id", "video_path"],
)
assert rows.label.isin([-1, 0, 1]).all()
media = sorted(rows.video_path.unique())
missing = [path for path in media if not Path(path).is_file()]
assert not missing, f"{len(missing)} missing videos: {missing[:10]}"
inventory = pd.read_csv(verifier / "coverage/INVENTORY.csv").rename(columns={"task_id": "task_name", "task": "task_id"})
assert sorted(inventory.task_id) == list(range(100))
reserve_line = (verifier / "overnight/HELDOUT_V3.md").read_text().split("Reserve tasks ", 1)[1].split(".", 1)[0]
reserved = set(map(int, reserve_line.split(", ")))
assert len(reserved) == 14 and not rows.task_id.isin(reserved).any()
counts = rows.groupby(["task_id", "predicate"], as_index=False).agg(
    samples=("label", "size"), episodes=("episode_id", "nunique"),
    positive=("label", lambda labels: labels.eq(1).sum()),
    negative=("label", lambda labels: labels.eq(0).sum()),
)
task_totals = rows.groupby("task_id", as_index=False).agg(
    rows=("label", "size"), checkpoint_episodes=("episode_id", "nunique"),
)
covered = counts.groupby("task_id").predicate.agg("|".join)
task_totals["checkpoint_predicates"] = task_totals.task_id.map(covered)
inventory = inventory[["task_id", "task_name", "scene", "n_demo_episodes", "goal_predicates"]].merge(
    task_totals, on="task_id", how="left", validate="one_to_one",
)
inventory[["rows", "checkpoint_episodes"]] = inventory[["rows", "checkpoint_episodes"]].fillna(0).astype(int)
inventory["checkpoint_predicates"] = inventory.checkpoint_predicates.fillna("")
inventory["status"] = [
    "reserved" if task in reserved else "labelled" if n_rows else "development_pending"
    for task, n_rows in zip(inventory.task_id, inventory.rows)
]
inventory["goal_predicates_pending"] = [
    "|".join(sorted(set(goal.split("|")) - set(have.split("|"))))
    for goal, have in zip(inventory.goal_predicates, inventory.checkpoint_predicates)
]
with (root / "task_coverage.csv").open("x") as handle:
    inventory.to_csv(handle, index=False)
with (root / "predicate_coverage.csv").open("x") as handle:
    counts.to_csv(handle, index=False)
print(f"{len(rows):,} rows across {len(media)} video files")
print(inventory.status.value_counts().to_string())
print(rows.groupby(["predicate", "label"]).size().unstack(fill_value=0).to_string())
print(f"{len(rows[['task_id', 'episode_id']].drop_duplicates())} unique demonstrations")
