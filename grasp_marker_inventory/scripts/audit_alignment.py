"""Collect published episode metadata and compare selected raw and exported actions."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
import urllib.request

from build_enriched_inventory import frame_intervals, valid_span
from enrich_inventory import ANN_REV, DEMO, EVIDENCE, RAW, RAW_REV, records
from presence_check import URL, resolve

API = "https://huggingface.co/api/datasets"
META = "meta/episodes"
COLUMNS = (
    "raw_episode_id", "annotation_path", "episode_index", "length", "task_index",
    "data/chunk_index", "data/file_index", "dataset_from_index", "dataset_to_index",
)


def get(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def metadata():
    import pyarrow.parquet as pq

    root = f"{API}/{DEMO}/tree/{ANN_REV}"
    chunks = json.loads(get(f"{root}/{META}"))
    for chunk in chunks:
        for file in json.loads(get(f'{root}/{chunk["path"]}')):
            if not file["path"].endswith(".parquet"):
                continue
            source = URL.format(repo=DEMO, rev=ANN_REV, path=file["path"])
            table = pq.ParquetFile(io.BytesIO(get(source))).read(columns=COLUMNS, use_threads=False)
            yield from table.to_pylist()


def open_range(fs, repo, revision, path):
    url, size = resolve(URL.format(repo=repo, rev=revision, path=path))
    return fs.open(url, "rb", block_size=1 << 16, cache_type="readahead", size=size)


def compare_proprio(fs, path, group, exported, frame_set):
    """Fit raw float-column identities on alternating frames and score held-out moving joints."""
    import h5py
    import numpy as np
    from presence_check import omnigibson_uuid

    offsets = range(-2, 3)
    joint_indices = [*range(3, 10), *range(24, 26), *range(28, 35), *range(49, 51), *range(53, 57)]
    by_frame = {row["frame_index"]: row["observation.state"] for row in exported if row["frame_index"] in frame_set}
    targets = {}
    for index in sorted(by_frame):
        obs = np.asarray(by_frame[index])
        if obs.shape == (61,):
            targets[index] = obs[joint_indices]
    with open_range(fs, RAW, RAW_REV, path) as source, h5py.File(source, "r") as h5:
        data = h5["data"]
        scene = json.loads(data.attrs["scene_file"])
        names = scene["objects_info"]["init_info"]
        robot_names = [name for name in ("robot", "robot_r1") if name in names]
        if len(robot_names) != 1:
            return {"status": "robot_identity_unresolved"}
        robot_uuid = omnigibson_uuid(robot_names[0])
        states = data[group]["state"]
        sizes = data[group]["state_size"]
        vectors = {}
        for index in targets:
            if index < 2 or index + 2 >= len(states):
                continue
            block = states[index - 2:index + 3]
            for offset, row, size in zip(offsets, block, sizes[index - 2:index + 3]):
                positions = np.flatnonzero(row[:int(size)] == robot_uuid)
                if len(positions) == 1 and positions[0] + 64 < size:
                    start = int(positions[0]) + 1
                    vectors[index + offset] = row[start:start + 64]
    frames = [index for index in targets if all(index + offset in vectors for offset in offsets)]
    if len(frames) < 8:
        return {"status": "too_few_indexed_samples", "frames": len(frames)}
    obs = np.stack([targets[index] for index in frames])
    scores = {}
    for offset in offsets:
        raw = np.stack([vectors[index + offset] for index in frames])
        moving = np.ptp(obs[::2], axis=0) > 0.02
        if not moving.any():
            continue
        differences = raw[:, :, None] - obs[:, None, moving]
        # Learn scalar column candidates on even-indexed observations and use odd indices for evaluation.
        columns = np.argmin(np.mean(differences[::2] ** 2, axis=0), axis=0)
        repeats = len(columns) - len(set(columns))
        held_out_errors = raw[1::2, columns] - obs[1::2, moving]
        scores[str(offset)] = {
            "held_out_rmse": float(np.sqrt(np.mean(held_out_errors ** 2))),
            "held_out_frames": len(held_out_errors), "moving_joint_channels": len(columns),
            "duplicate_column_choices": repeats, "raw_float_columns_after_uuid": columns.tolist(),
        }
    return {"status": "compared", "offset_scores": scores}


def compare(fs, marker, meta, ann, proprio=False):
    import h5py
    import numpy as np
    import pyarrow.parquet as pq

    path = marker["path"]
    group = marker["replayed_group"]
    with open_range(fs, RAW, RAW_REV, path) as source, h5py.File(source, "r") as h5:
        action = h5["data"][group]["action"][()]
    chunk, file = (meta[key] for key in ("data/chunk_index", "data/file_index"))
    shard = f"data/chunk-{chunk:03d}/file-{file:03d}.parquet"
    start, stop = (meta[key] for key in ("dataset_from_index", "dataset_to_index"))
    result = {"path": path, "group": group, "action_rows": len(action), "published_length": meta["length"]}
    offsets = Counter()
    with open_range(fs, DEMO, ANN_REV, shard) as source:
        parquet = pq.ParquetFile(source)
        exported = []
        for i in range(parquet.num_row_groups):
            row_group = parquet.metadata.row_group(i)
            # dataset_from_index is global. Use the Parquet index statistics to locate the episode.
            index_columns = [
                row_group.column(j) for j in range(row_group.num_columns) if row_group.column(j).path_in_schema == "index"
            ]
            stats = index_columns[0].statistics if index_columns else None
            if stats is not None and stats.has_min_max and (stats.max < start or stats.min >= stop):
                continue
            columns = ["index", "episode_index", "frame_index", "action"]
            if proprio:
                columns.append("observation.state")
            table = parquet.read_row_group(i, columns=columns, use_threads=False)
            exported.extend(
                row for row in table.to_pylist() if row["episode_index"] == meta["episode_index"]
            )
    if not exported:
        raise ValueError(f"No rows for {path} in {shard}")
    exported.sort(key=lambda row: row["frame_index"])
    exported_indices = [r["frame_index"] for r in exported]
    result["published_indices_contiguous"] = exported_indices == list(range(len(exported_indices)))
    boundaries = set()
    if ann:
        boundaries.update(
            frame for segment in ann["segments"]
            for interval in frame_intervals(segment.get("frame_duration")) if valid_span(interval)
            for frame in interval
        )
    frame_set = {0, 1, len(exported) - 2, len(exported) - 1, *range(0, len(exported), max(len(exported) // 10, 1))}
    frame_set.update(boundaries)
    candidates = {
        -1, 0, 1,
        *([ann["valid_duration"][0], ann["valid_duration"][0] - 1, ann["valid_duration"][0] + 1]
          if ann and isinstance(ann.get("valid_duration"), list) and len(ann["valid_duration"]) == 2 else []),
    }
    trials = Counter()
    for row in exported:
        frame = row["frame_index"]
        if frame not in frame_set:
            continue
        observed = np.asarray(row["action"])
        for offset in candidates:
            raw_frame = frame + offset
            if 0 <= raw_frame < len(action) and observed.shape == action[raw_frame].shape:
                trials[offset] += 1
                offsets[offset] += int(np.allclose(observed, action[raw_frame], rtol=0, atol=1e-6))
    result["action_offset_trials"] = {k: {"matches": offsets[k], "tested": trials[k]} for k in sorted(trials)}
    result["annotation_task_duration"] = ann.get("task_duration") if ann else None
    result["annotation_valid_duration"] = ann.get("valid_duration") if ann else None
    if proprio:
        result["proprioception_offset_trials"] = compare_proprio(fs, path, group, exported, frame_set)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", nargs="*", metavar="RAW_PATH")
    parser.add_argument("--proprio", action="store_true", help="Cross-check the index against moving robot joints")
    args = parser.parse_args()
    destination = EVIDENCE / "published_episodes.jsonl"
    if not destination.exists():
        rows = list(metadata())
        ids = {r["raw_episode_id"] for r in rows}
        if len(rows) != 20000 or len(ids) != 20000:
            raise ValueError(f"Expected 20,000 unique published episodes, found {len(rows)} rows and {len(ids)} IDs")
        tmp = destination.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(row) + "\n" for row in rows))
        tmp.replace(destination)
        print(f"Wrote {len(rows)} published episode records")
    if args.probe:
        import fsspec

        published = {int(r["raw_episode_id"]): r for r in map(json.loads, destination.read_text().splitlines())}
        markers = records(EVIDENCE / "enriched_markers.jsonl")
        ann = records(EVIDENCE / "enriched_annotations.jsonl")
        legacy = records(EVIDENCE / "annotation_summaries_2026_demos.jsonl")
        fs = fsspec.filesystem("http", headers={"User-Agent": "dataset-inventory-script"})
        with open(EVIDENCE / "alignment_action_spot_checks.jsonl", "a", buffering=1) as out:
            for path in args.probe:
                info = published[int(Path(path).stem.split("_")[-1])]
                annotation = ann.get(info["annotation_path"]) or legacy.get(info["annotation_path"])
                if annotation and "segments" not in annotation:
                    annotation = dict(annotation, segments=[])
                try:
                    result = compare(fs, markers[path], info, annotation, proprio=args.proprio)
                except Exception as exc:
                    result = {"path": path, "error": type(exc).__name__}
                out.write(json.dumps(result) + "\n")
                print(json.dumps(result))


if __name__ == "__main__":
    main()
