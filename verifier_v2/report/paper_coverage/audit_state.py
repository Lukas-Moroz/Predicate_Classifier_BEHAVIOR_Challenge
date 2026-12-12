"""Audit published Phase 2 development state tables and summarize usable label coverage."""
import csv
from pathlib import Path
import sys

import pandas as pd

V = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V / "jobs"))
from phase2_splits import RESERVED

root = V / "jobs/phase2_work/state/batch"
expected = {"frozen": {47, 70}, "toggled_on": {0, 30, 66, 70, 77, 92}}
results = []
for predicate, ids in expected.items():
    for task in sorted(ids):
        assert task not in RESERVED
        task_dir = root / predicate / str(task)
        assert (task_dir / "READY").is_file()
        episodes = sorted(p for p in task_dir.iterdir() if p.is_dir() and (p / "READY").is_file())
        assert len(episodes) == 20
        pieces = []
        for episode in episodes:
            data = pd.read_parquet(episode / "samples.parquet",
                                   columns=["sample_id", "task_id", "episode_id", "predicate", "label", "split"])
            side = pd.read_parquet(episode / "samples_extra.parquet",
                                   columns=["sample_id", "label_state", "raw_row", "frame_in_episode"])
            assert data.task_id.eq(task).all() and data.predicate.eq(predicate).all()
            assert data.episode_id.eq(int(episode.name)).all() and data.split.nunique() == 1
            assert not data.split.eq("test_heldout_task").any()
            assert data.sample_id.equals(side.sample_id) and data.label.eq(side.label_state).all()
            assert side.raw_row.eq(side.frame_in_episode - 2).all() and data.label.isin([-1, 0, 1]).all()
            pieces.append(data)
        data = pd.concat(pieces, ignore_index=True)
        assert data.sample_id.is_unique
        pool = data[data.split.isin(("train", "val"))]
        results.append({
            "predicate": predicate, "task": task, "episodes": len(episodes),
            "rows": len(data), "positive_rows": int(data.label.eq(1).sum()),
            "negative_rows": int(data.label.eq(0).sum()), "unknown_rows": int(data.label.eq(-1).sum()),
            "pool_rows": len(pool), "pool_positive_rows": int(pool.label.eq(1).sum()),
            "pool_negative_rows": int(pool.label.eq(0).sum()),
            "pool_unknown_rows": int(pool.label.eq(-1).sum()),
        })
with Path(sys.argv[1]).open("x") as handle:
    writer = csv.DictWriter(handle, fieldnames=results[0])
    writer.writeheader()
    writer.writerows(results)
