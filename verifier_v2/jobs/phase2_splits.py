"""Resolve development splits consistently across the new predicate builders."""
from pathlib import Path

import pandas as pd

V = Path(__file__).resolve().parents[1]
RESERVED = frozenset({11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96})


def for_task(task):
    assert task not in RESERVED
    sources = ["train_sets/open_v2", "data", "data_relational", "train_sets/inside_v2",
               "train_sets/toggled_v1", "data_relational/ontop_v2", "data_state"]
    files = [V / directory / "samples.parquet" for directory in sources]
    files.extend(V / directory / "samples_v3.parquet"
                 for directory in ("jobs/open33_work/work", "overnight/open_v3/work"))
    splits = {}
    for path in files:
        if not path.is_file():
            continue
        frame = pd.read_parquet(path, columns=["task_id", "episode_id", "split"],
                                filters=[("task_id", "=", task)]).drop_duplicates()
        for tid, episode, split in frame.itertuples(index=False, name=None):
            assert split != "test_heldout_task"
            assert splits.setdefault((tid, episode), split) == split, (path, tid, episode)
    return splits
