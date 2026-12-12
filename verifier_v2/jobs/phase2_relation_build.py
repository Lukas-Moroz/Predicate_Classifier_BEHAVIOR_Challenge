"""Build relation crops from finalized direct callbacks on staged published media."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

v = Path(__file__).resolve().parents[1]
manifest, replay_file, output = map(Path, sys.argv[1:])
request = json.loads(manifest.read_text())
task = int(request["task"])
assert task not in {11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96}
data_root = Path(request["media_root"])
raw = Path(request["raw"])
assert data_root.is_absolute() and raw.resolve() == (data_root / "raw/rawdata" / f"task-{task:04d}" / raw.name).resolve()
sys.path.insert(0, str(v / "data_relational"))
import build_relational_v2 as build
from build_inside import open_asset, read_geometry

meta = pd.read_parquet(data_root / "raw/demos/meta/episodes" / f"chunk-{task:03d}/file-000.parquet")
meta = meta.sort_values("episode_index")
raw_id = int(raw.stem.split("_")[-1])
selected = meta[meta.raw_episode_id.eq(raw_id)]
assert len(selected) == 1
row = selected.iloc[0].copy()
from phase2_splits import for_task
pool_splits = for_task(task)
for path in (v / "train_sets/open_v2/samples.parquet", v / "jobs/open33_work/work/samples_v3.parquet"):
    if path.is_file():
        known = pd.read_parquet(path, columns=["task_id", "episode_id", "split"],
                                filters=[("task_id", "=", task)]).drop_duplicates()
        for t, e, split in known.itertuples(index=False, name=None):
            assert pool_splits.setdefault((t, e), split) == split
split = pool_splits.get((task, int(row.episode_index)), "train")
assert split != "test_heldout_task"
demos = data_root / "raw/demos"
chunk = f"chunk-{task:03d}"
key = build.VIDEO_KEY
row["video_path"] = str(demos / key / chunk / f"file-{int(row[f'{key}/file_index']):03d}.mp4")
row["video_start"] = round(row[f"{key}/from_timestamp"] * 30)
row["data_path"] = str(demos / "data" / chunk / f"file-{int(row['data/file_index']):03d}.parquet")
row["ann_path"] = str(demos / row.annotation_path)
row["state_path"] = str(data_root / "states" / f"{raw_id:08d}.npz")
row["task_name"] = request["name"]
row["scene"] = request["scene"]
build.DATA = data_root
legacy_geometry = build.geometry


def geometry(category, model, expected, container):
    path = request.get("assets", {}).get(model)
    if not path:
        return legacy_geometry(category, model, expected, container)
    with open_asset(Path(path)) as (stage, digest):
        assert digest == expected
        return read_geometry(stage, container)


build.geometry = geometry
with replay_file.open() as handle:
    header = json.loads(next(handle))
    records = [json.loads(line) for line in handle]
assert len(records) == 2 * header["steps"], "Replay has incomplete callbacks"
names = {(predicate, a, b) for predicate, a, b in header["names"]}
truth = {key: np.full(header["steps"], -1, dtype=np.int8) for key in names}
for r in records:
    if r["after_step"]:
        for item in r["values"]:
            key = (item["predicate"], *item["args"])
            if key in truth:
                assert isinstance(item["value"], bool)
                assert truth[key][r["raw_row"]] == -1
                truth[key][r["raw_row"]] = int(item["value"])
assert all((values >= 0).all() for values in truth.values())
phrases = {"inside": "is inside", **build.PREDICATES}
rows, extras = [], []
for predicate in sorted({key[0] for key in names}):
    pairs = sorted(key for key in names if key[0] == predicate)
    build.PREDICATES = {predicate: phrases[predicate]}

    def load_truth(_path):
        return header, pairs, truth

    build.load_relations = load_truth
    for main, extra in build.build_episode(task, row, split, row, replay_file):
        rows.append(main)
        extras.append(extra)
samples, side = pd.DataFrame(rows), pd.DataFrame(extras)
assert not samples.empty and set(samples.predicate) == {key[0] for key in names}
assert samples.sample_id.is_unique and samples.sample_id.equals(side.sample_id)
assert samples.label.eq(side.label_replay).all()
assert side.raw_row.eq(side.frame_in_episode - 2).all()
build.mark_conflicting_referents(samples, side)
samples.to_parquet(output / "samples.parquet", index=False)
side.to_parquet(output / "samples_extra.parquet", index=False)
