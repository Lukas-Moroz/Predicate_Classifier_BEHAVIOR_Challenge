"""Read and validate the pilot builder's artifacts without changing them."""

import hashlib
import json

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

CABINET = "top_cabinet_tynnnw_1"
DOORS = ("left", "right")
JOINTS = ("j_leftdoor", "j_rightdoor")
IMAGE_SHAPE = (128, 128, 3)
OPEN_FRACTION = 0.05
SOURCE_FPS = 30
TIMESTAMP_TOLERANCE = 5e-5
TARGETS = (*DOORS, "cabinet")
LABEL_COLUMNS = [f"open_{door}" for door in DOORS]
TARGET_COLUMNS = [*LABEL_COLUMNS, "open_target"]
COLUMNS = [
    "episode_index", "raw_episode_id", "task_instance_id", "frame_index", "timestamp", "raw_row", "img_idx",
    "open_target", "open_frac_left", "open_frac_right", "label_limit_sensitive", "vis_center_in_image",
    "raw_row_visual", "flag_any", "flag_not_in_view", "split", "skill",
    "target_serialized_this_row", "target_last_serialized_row",
]
SPLITS = ("train", "validation", "test")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def class_counts(labels):
    return {
        door: {"closed": int(len(labels) - labels[:, i].sum()), "open": int(labels[:, i].sum())}
        for i, door in enumerate(TARGETS)
    }


def load_pilot(dataset, limits_path):
    index_path = dataset / "index_qc.parquet"
    index = pd.read_parquet(index_path, columns=COLUMNS, engine="pyarrow")
    require(len(index) > 0 and not index.isna().any().any(), "Empty dataset or missing index values")
    index["visible"] = ~index.flag_not_in_view
    index["primary"] = ~index.flag_any
    index["door_skill"] = index.skill.str.contains(r"open door|close door", case=False, regex=True)
    dataset_manifest = dataset / "manifest.json"
    frame_hashes = json.loads(dataset_manifest.read_text())["frame_files_sha256"]
    asset = json.loads(limits_path.read_text())["tynnnw"]
    require(not asset["openable_joint_ids"], "Unexpected Open joint metadata")
    limits = asset["joints"]
    require(tuple(joint["name"] for joint in limits) == JOINTS, "Unexpected joint order in limit evidence")
    lower = np.array([joint["lower_rad"] for joint in limits])
    upper = np.array([joint["upper_rad"] for joint in limits])
    require(np.isfinite([lower, upper]).all() and (upper > lower).all(), "Invalid joint limits")
    threshold = (1 - OPEN_FRACTION) * lower + OPEN_FRACTION * upper

    episodes = {}
    image_paths = {}
    rows = []
    events = []
    require(not index.duplicated(["episode_index", "frame_index"]).any(), "Duplicate published frame")
    for episode, group in index.groupby("episode_index"):
        episode = int(episode)
        group = group.sort_values("frame_index").copy()
        require(group.raw_episode_id.nunique() == group.task_instance_id.nunique() == 1,
                f"Episode {episode} has inconsistent identities")
        raw_id = int(group.raw_episode_id.iloc[0])
        task_id = int(group.task_instance_id.iloc[0])
        frame = group.frame_index.to_numpy()
        raw_row = group.raw_row_visual.to_numpy()
        timestamps = group.timestamp.to_numpy(dtype=np.float64)
        require(np.array_equal(frame, 3 * np.arange(len(group))) and np.all(np.diff(timestamps) > 0)
                and np.isfinite(timestamps).all(), f"Unexpected published frame sequence in episode {episode}")
        require(np.allclose(timestamps, timestamps[0] + frame / SOURCE_FPS, atol=TIMESTAMP_TOLERANCE, rtol=0),
                f"Unexpected published frame clock in episode {episode}")
        require(np.array_equal(group.raw_row, np.maximum(frame - 1, 0)),
                f"Unexpected original builder mapping in episode {episode}")
        require(np.array_equal(group.img_idx.to_numpy(), np.arange(len(group))),
                f"Unexpected image mapping in episode {episode}")
        image_path = dataset / f"frames_{raw_id:08d}.npy"
        image_sha256 = sha256(image_path)
        require(image_sha256 == frame_hashes[image_path.name], f"RGB fingerprint changed in {image_path}")
        images = np.load(image_path, mmap_mode="r", allow_pickle=False)
        require(images.shape == (len(group), *IMAGE_SHAPE) and images.dtype == np.uint8,
                f"Unexpected image shape or dtype in {image_path}")
        image_paths[episode] = image_path
        del images

        label_path = dataset / f"labels_{raw_id:08d}.npz"
        with np.load(label_path, allow_pickle=False) as state:
            joints = state[f"joint_pos/{CABINET}"]
            stored_open = state[f"open/{CABINET}"]
            present = state[f"present/{CABINET}"]
            last_row = state[f"last_row/{CABINET}"]
            length = int(state["T"])
        require(joints.shape == (length, len(DOORS)) and raw_row[-1] < length and np.isfinite(joints).all(),
                f"Invalid joint positions in {label_path}")
        require(np.array_equal(raw_row, np.clip(frame - 2, 0, length - 1)),
                f"Unexpected QC visual mapping in episode {episode}")
        labels = joints > threshold
        sampled = labels[raw_row]
        fractions = (joints[raw_row] - lower) / (upper - lower)
        require(np.allclose(fractions, group[["open_frac_left", "open_frac_right"]], atol=1e-7),
                f"Joint order or open fractions disagree in {label_path}")
        require(np.array_equal(labels.any(axis=1), stored_open)
                and np.array_equal(sampled.any(axis=1), group.open_target.to_numpy()),
                f"Derived door labels disagree with the cabinet predicate in {label_path}")
        builder_row = group.raw_row.to_numpy()
        require(np.array_equal(present[builder_row], group.target_serialized_this_row)
                and np.array_equal(last_row[builder_row], group.target_last_serialized_row)
                and np.array_equal(last_row, np.maximum.accumulate(np.where(present, np.arange(length), 0)))
                and present[0], f"Unexpected state serialization provenance in {label_path}")
        group["target_serialized_this_row"] = present[raw_row]
        group["target_last_serialized_row"] = last_row[raw_row]
        group["episode_progress"] = frame / frame[-1]
        states = np.column_stack((labels, stored_open))
        raw_events, target_indices = np.nonzero(states[1:] != states[:-1])
        require(present[raw_events + 1].all(), f"Unserialized state change in {label_path}")
        for row, i in zip(raw_events + 1, target_indices):
            # Raw row r appears at published frame r + 2 under the QC alignment.
            time = timestamps[0] + (int(row) + 2) / SOURCE_FPS
            events.append({
                "episode_index": episode, "raw_episode_id": raw_id, "target": TARGETS[i], "raw_row": int(row),
                "timestamp": time, "direction": "opening" if states[row, i] else "closing",
                "within_rgb_span": bool(time <= timestamps[-1] + TIMESTAMP_TOLERANCE),
            })
        group[LABEL_COLUMNS] = sampled
        rows.append(group)
        episodes[episode] = {
            "episode_index": episode,
            "raw_episode_id": raw_id,
            "task_instance_id": task_id,
            "frames": len(group),
            "class_counts": class_counts(group[TARGET_COLUMNS].to_numpy()),
            "raw_transitions": {target: int((target_indices == i).sum()) for i, target in enumerate(TARGETS)},
            "frustum_center_frames": int(group.vis_center_in_image.sum()),
            "serialized_frames": int(group.target_serialized_this_row.sum()),
            "cabinet_limit_sensitive_frames": int(group.label_limit_sensitive.sum()),
            "image_file": image_path.name,
            "image_sha256": image_sha256,
            "label_file": label_path.name,
            "label_sha256": sha256(label_path),
        }
    for field in ("raw_episode_id", "task_instance_id"):
        require(len({item[field] for item in episodes.values()}) == len(episodes),
                f"Repeated {field}. Review grouping before creating splits.")
    source = {
        "index": index_path.name, "index_sha256": sha256(index_path), "raw_row_alignment": "clip(frame - 2)",
        "dataset_manifest_sha256": sha256(dataset_manifest), "joint_limits_sha256": sha256(limits_path),
        "target": CABINET, "joints": JOINTS, "open_fraction": OPEN_FRACTION,
        "threshold_radians": threshold.tolist(), "image_shape_hwc": IMAGE_SHAPE,
    }
    return pd.concat(rows, ignore_index=True), episodes, image_paths, events, source


def split_episodes(rows, episodes, split_path):
    published = json.loads(split_path.read_text())
    split_ids = {split: published["val" if split == "validation" else split] for split in SPLITS}
    combined = [episode for ids in split_ids.values() for episode in ids]
    require([len(split_ids[split]) for split in SPLITS] == [6, 1, 3]
            and len(combined) == len(set(combined)) and set(combined) == set(episodes),
            "The final QC split must assign all episodes exactly once in a 6/1/3 split")
    splits = {}
    for split, ids in split_ids.items():
        selected = rows[rows.episode_index.isin(ids)]
        published_name = "val" if split == "validation" else split
        require(selected.split.eq(published_name).all(), f"Index split disagrees with splits.json for {split}")
        primary_visible = selected.primary & selected.visible
        splits[split] = {
            "n_episodes": len(ids),
            "n_frames": len(selected),
            "n_uncertain": int((~selected.primary).sum()),
            "n_outside_view": int((~selected.visible).sum()),
            "n_primary_visible": int(primary_visible.sum()),
            "n_primary_visible_door_skill": int((primary_visible & selected.door_skill).sum()),
            "class_counts": class_counts(selected[TARGET_COLUMNS].to_numpy()),
            "episodes": [episodes[episode] for episode in ids],
        }
    return splits


class PilotImages(Dataset):
    def __init__(self, rows, image_paths):
        self.episodes = rows.episode_index.to_numpy()
        self.indices = rows.img_idx.to_numpy()
        self.labels = rows[LABEL_COLUMNS].to_numpy(dtype=np.float32)
        self.paths = image_paths
        self.images = {}

    def __len__(self):
        return len(self.indices)

    def __getitem__(self, i):
        episode = self.episodes[i]
        if episode not in self.images:
            self.images[episode] = np.load(self.paths[episode], mmap_mode="r", allow_pickle=False)
        rgb = self.images[episode][self.indices[i]].copy()
        return torch.from_numpy(rgb).permute(2, 0, 1), torch.from_numpy(self.labels[i])
