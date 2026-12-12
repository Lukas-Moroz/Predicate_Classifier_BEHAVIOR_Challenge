"""Run the existing OPEN pipeline for one newly staged category and task."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

stage, folder, category, task_id = sys.argv[1:]
task = int(task_id)
root = Path(folder)
v = Path(__file__).resolve().parents[1]
reserved = {11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96}
assert task not in reserved
labels = {"oven": "oven", "washer": "washer", "toolbox": "toolbox", "laptop": "laptop",
          "door": "door", "car": "car", "sliding_door": "sliding door",
          "recycling_bin": "recycling bin", "countertop": "flip-up countertop"}
assert category in labels
if stage == "metadata":
    with (v / "coverage/INVENTORY.csv").open() as store:
        info = next(row for row in csv.DictReader(store) if int(row["task"]) == task)
    data = json.dumps({task: {"name": info["task_id"], "scene": info["scene"]}}, indent=2) + "\n"
    target = root / "work/tasks.json"
    if target.exists():
        assert target.read_text() == data
    else:
        target.write_text(data)
    sys.exit(0)

sys.path[:0] = [str(root / "scripts")]
import common
import build_candidates as build
import extract_states as extract

common.CATEGORY[category] = (labels[category], f"the {labels[category]} is open")
candidate = root / f"work/cand_task{task}.parquet"
if stage == "assemble":
    import assemble_v3
    from phase2_splits import for_task
    assemble_v3.inherited_splits = lambda: for_task(task)
    assemble_v3.splits_for = lambda t, eps, inherited: {e: inherited.get((t, e), "train") for e in eps}
    assemble_v3.main()
    sys.exit(0)
if candidate.exists():
    sys.exit(0)

import subprocess
import pandas as pd

extract.CATS = {category}
goal = json.loads((v / "coverage/goal_atoms.json").read_text())[str(task)]
original_resolve = build.resolve_targets

def resolve(annotations, metadata):
    targets = original_resolve(annotations, metadata)
    for atom in goal["atoms"]:
        if atom[0] == "open" and len(atom) == 3:
            name = metadata["inst_to_name"].get(atom[2])
            if name in metadata["objects"] and metadata["init_info"][name]["category"] == category:
                targets.setdefault(atom[2], set()).add(name)
    return targets

build.resolve_targets = resolve
base_from_state = common.load_state
resolved = {}
assets = {}
for episode in common.episodes(task).itertuples():
    target = Path(episode.state_path)
    recording = root / "raw/rawdata" / f"task-{task:04d}/episode_{episode.raw_episode_id:08d}.hdf5"
    if not target.exists():
        pending = target.with_suffix(".part.npz")
        extract.main(str(recording), str(pending))
        pending.replace(target)
    data, meta = base_from_state(target)
    try:
        ann = json.loads(Path(episode.ann_path).read_text())
        matches = set().union(*build.resolve_targets(ann, meta).values())
        matches = {name for name in matches if meta["init_info"][name]["category"] == category}
        assert matches, (task, episode.raw_episode_id, category, "no grounded OPEN goal or OPEN/CLOSE annotation")
        resolved[str(target)] = matches
        for name in sorted(matches):
            item = meta["init_info"][name]
            model = item["model"]
            assert item["expected_file_hash"], (recording, name, "missing USD fingerprint")
            register = (item["expected_file_hash"], data[f"joint_pos/{name}"].shape[1])
            assert assets.setdefault(model, register) == register, (recording, name, "model or layout differs across episodes")
    finally:
        data.close()
assert assets
asset_root = Path("/mnt/lustre/koa/scratch/lmoroz/og/data")
from hashlib import md5


def digest(path):
    return md5(path.read_bytes()).hexdigest() if path.is_file() else None


limits = {}
for model, (expected, count) in assets.items():
    member = f"objects/{category}/{model}/usd/{model}.encrypted.usd"
    installed = asset_root / "behavior-1k-assets" / member
    exact = installed
    if digest(exact) != expected:
        variants = ("3.7.2rc1", "3.9.0rc9", "3.9.0rc8", "3.9.0rc7", "3.9.0rc6", "3.9.0rc5", "3.9.0")
        for version in variants:
            stem = f"behavior-1k-assets-{version}"
            exact = root / "archive" / f"{stem}__{model}.encrypted.usd"
            if not exact.exists():
                subprocess.run([sys.executable, str(v / "coverage/open_ext/scripts/fetch_asset_versions.py"),
                                "9f0d57d465726976ed98138d3f8b8ca3e2186775", member, str(root / "archive"),
                                f"{stem}.zip"], check=True)
            if digest(exact) == expected:
                break
    assert digest(exact) == expected, (task, category, model, "recording-matched USD unavailable", expected)
    evidence = root / "evidence" / f"{model}.json"
    if not evidence.exists():
        pending = evidence.with_suffix(".tmp")
        subprocess.run([sys.executable, str(v / "data_open_v2/scripts/read_usd_open_meta.py"),
                        str(asset_root / "omnigibson.key"), str(pending), f"{model}={exact}"], check=True)
        pending.replace(evidence)
    metadata = json.loads(evidence.read_text())[model]
    assert metadata["encrypted_md5"] == expected
    assert not metadata["openable_both_sides"] and not any("direction" in key for key in metadata["metadata_keys"]), metadata
    joints = metadata["joints"]
    assert len(joints) == count
    relevant = set((metadata["openable_joint_ids"] or {}).values()) or {j["name"] for j in joints}
    assert relevant <= {j["name"] for j in joints}
    rules = []
    for joint in joints:
        kind = joint["type"]
        assert kind in {"PhysicsRevoluteJoint", "PhysicsPrismaticJoint"}, (model, joint)
        lo, hi = (joint[k] for k in ("physics:lowerLimit", "physics:upperLimit"))
        assert np.isfinite([lo, hi]).all() and lo < hi, (model, joint)
        if kind == "PhysicsRevoluteJoint":
            lo, hi = np.deg2rad([lo, hi])
        rules.append({"name": joint["name"], "revolute": kind == "PhysicsRevoluteJoint",
                      "axis_idx": build.axis_index(joint), "lo": float(lo), "hi": float(hi),
                      "relevant": joint["name"] in relevant})
    common.obj_meta(category, model)
    limits[model] = {"joints": rules, "recording_hash": expected}


def load_targets(path):
    data, meta = base_from_state(path)
    meta["objects"] = sorted(resolved[str(path)])
    return data, meta


build.load_state = load_targets
build.limits_table = lambda: limits
pending = candidate.with_suffix(".tmp.parquet")
build.main(str(pending), str(task))
episode_ids = pd.read_parquet(pending, columns=["episode_id"]).episode_id.unique()
assert len(episode_ids) == len(resolved), "Missing projected-crop rows for a staged episode"
depth = root / f"work/depth_task{task}_all.parquet"
subprocess.run([sys.executable, str(root / "scripts/occlusion_depth.py"), str(pending), str(task),
                str(depth.with_suffix(".tmp")), ",".join(map(str, sorted(episode_ids)))], check=True)
depth.with_suffix(".tmp").replace(depth)
pending.replace(candidate)
