"""Build shared-schema ToggledOn samples and their raw-state sidecar."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from crops import asset_corners, model, projected_crop
from state_data import (TARGETS, VERIFIER, annotation, cameras, episodes, known_changes, media, phases,
                        raw_path, read_states)

HELD_OUT = 89
OFFSET = -2
BASE_STRIDE = 9
DENSE_STRIDE = 2
DENSE_HALF = 45


def inherited_splits():
    result = {}
    for directory in ("data", "data_relational"):
        path = VERIFIER / directory / "samples.parquet"
        keys = pd.read_parquet(path, columns=["task_id", "episode_id", "split"]).drop_duplicates()
        for task, episode, split in keys.itertuples(index=False, name=None):
            key = (task, episode)
            if result.setdefault(key, split) != split:
                raise ValueError(f"Existing datasets disagree about episode {key}")
    return result


def assign_split(task, episode, rank, existing):
    inherited = existing.get((task, episode))
    if task == HELD_OUT:
        if inherited not in (None, "test_heldout_task"):
            raise ValueError(f"Held-out task {task} has an inherited {inherited} episode {episode}")
        return "test_heldout_task"
    if inherited == "test_heldout_task":
        raise ValueError(f"Task {task} already has held-out status in a shared dataset")
    return inherited or {0: "test_episode", 1: "val"}.get(rank, "train")


def sampled_frames(length, transitions):
    frames = set(range(0, length, BASE_STRIDE))
    for transition in transitions:
        f = int(transition) - OFFSET
        frames.update(range(max(-OFFSET, f - DENSE_HALF), min(length, f + DENSE_HALF + 1), DENSE_STRIDE))
        frames.update(range(max(-OFFSET, f-1), min(length, f+2)))
    return sorted(f for f in frames if f + OFFSET >= 0)


def build_episode(task, ep, split):
    instance, _, query = TARGETS[task]
    source = raw_path(task, ep)
    base, targets, details = read_states(source, [instance])
    (name, target), = targets.items()
    data, video, video_start = media(task, ep)
    camera = cameras(data, ep)
    length = ep["length"]
    if length + OFFSET > len(base):
        raise ValueError(f"Published episode exceeds raw state coverage: {source}")
    stage = phases(annotation(ep), length)
    values = target["values"]["ToggledOn"]
    transition = known_changes(values[:, 0])
    corners = asset_corners(target["asset"])
    rows, extras = [], []
    for f in sampled_frames(length, transition):
        r = f + OFFSET
        projection = projected_crop(corners, target["pose"][r], base[r], camera[f])
        if projection is None:
            continue
        crop, raw_box, in_view = projection
        bit, steps = values[r]
        label = int(bit) if np.isfinite(bit) else -1
        neighbors = values[max(0, r-1):r+2, 0]
        finite_neighbors = neighbors[np.isfinite(neighbors)]
        near_flip = int(np.min(abs(transition - r))) if len(transition) else None
        flags = []
        if label == -1:
            flags.append("state_unknown")
        if raw_box is None:
            flags.append("pose_unknown")
        elif in_view < 0.999:
            flags.append("crop_clipped")
        if len(set(finite_neighbors)) > 1:
            flags.append("offset_ambiguous")
        if near_flip is not None and near_flip <= 2:
            flags.append("near_toggle_transition")
        sample_id = f"toggled_on_{task:04d}_{ep['episode_index']:05d}_{f:06d}_{name}"
        rows.append(dict(sample_id=sample_id, task_id=task, task_name=TASK_NAMES[task],
                         scene=details["scene"], episode_id=ep["episode_index"],
                         frame=video_start + f, camera="head", video_path=str(video),
                         crop_x0=crop[0], crop_y0=crop[1], crop_x1=crop[2], crop_y1=crop[3],
                         crop_source="sim_projected" if raw_box is not None else "full_frame",
                         predicate="toggled_on", args=name, object_category=target["asset"]["category"],
                         query_text=query, label=label, flags="|".join(flags), t_seconds=f / 30.0,
                         phase_name=stage[f], split=split))
        extras.append(dict(sample_id=sample_id, raw_episode_id=ep["raw_episode_id"],
                           frame_in_episode=f, raw_row=r, state_source_row=int(target["source_row"][r]),
                           toggle_value_raw=None if label == -1 else float(bit),
                           hand_in_marker_steps_raw=None if label == -1 else int(steps),
                           model=target["asset"]["model"], bddl_instance=instance,
                           projected_fraction=in_view, rows_to_toggle=near_flip))
    info = dict(**details, task=task, episode_id=ep["episode_index"], raw_episode_id=ep["raw_episode_id"],
                split=split, video_start=video_start, published_length=length, target=name,
                model=target["asset"]["model"], raw_toggle_rows=transition.tolist(), rows=len(rows),
                **{f"label_{label}": sum(row["label"] == label for row in rows) for label in (-1, 0, 1)})
    return rows, extras, info


TASK_NAMES = {
    0: "turning_on_radio", 70: "thawing_frozen_food", 77: "installing_a_modem", 89: "installing_a_fax_machine",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--episodes", type=int, default=6)
    args = parser.parse_args()
    out = args.output
    for member in ("samples.parquet", "samples_extra.parquet", "episodes.jsonl"):
        if (out / member).exists():
            raise FileExistsError(out / member)
    out.mkdir(parents=True, exist_ok=True)
    splits = inherited_splits()
    rows, extras, episode_records = [], [], []
    for task in TARGETS:
        selected = episodes(task, args.episodes)
        if len(selected) != args.episodes:
            raise ValueError(f"Task {task} returned only {len(selected)} episode records")
        for rank, ep in enumerate(selected):
            split = assign_split(task, ep["episode_index"], rank, splits)
            main_rows, extra_rows, info = build_episode(task, ep, split)
            if not main_rows:
                raise ValueError(f"No sample crops for {task}, episode {ep['episode_index']}")
            rows.extend(main_rows)
            extras.extend(extra_rows)
            episode_records.append(info)
            print(json.dumps(info), flush=True)
    pd.DataFrame(rows, columns=list(model.REQUIRED_COLUMNS)).to_parquet(out / "samples.parquet", index=False)
    pd.DataFrame(extras).to_parquet(out / "samples_extra.parquet", index=False)
    (out / "episodes.jsonl").write_text("".join(json.dumps(info) + "\n" for info in episode_records))


if __name__ == "__main__":
    main()
