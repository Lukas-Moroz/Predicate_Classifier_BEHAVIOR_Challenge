"""Build ontop/nextto/touching/under samples from contact-replay output for any replayed task (67, 70, 85).

Claude, 2026-12-01. Generalizes build_relational.py (kept; it produced ontop_v1): object pairs, scales, assets and recording
versions come from each run's relations.jsonl header instead of hardcoded task-67 names. Label = simulator value at the aligned row (DATA_REPORT.md, 'Relational label rule, v2'); -1 never
assigned for flags. Sampling, the -2 row offset, projected crops, depth visibility, and the sidecar follow build_inside.py / build_relational.py.
Splits: whole episodes. Task 85 is `test_heldout_task`; other episodes take the split they already have in OPEN
(../data), INSIDE (samples.parquet), or state (../data_state) data; the builder asserts these agree.
Rows for the replayed `inside` atoms are NOT rebuilt here (INSIDE labels already exist offline in samples.parquet).

Usage: build_relational_v2.py OUT_DIR [--tasks 70 85] [--runs-glob 'replay-*'] [--workers 3]   (run with the `pyusd` array)
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from types import SimpleNamespace

import h5py
import numpy as np
import pandas as pd

from build_inside import (ALIGNMENT_BAND, ASSETS, CORNERS, D85, DATA, HERE, NAMES, ROW_OFFSET, TASK85, depth_evidence,
                          depth_frames, geometry)
from common import CAMERA, TASKS, crop_from_raw, episodes, load_state, project_box, to_camera
from assemble import README_COLS
from build_candidates import skill_at
from occlusion_depth import DKEY
from probe_task67 import extract_poses

PREDICATES = {"ontop": "is on top of", "nextto": "is next to", "touching": "is touching", "under": "is under"}
EVALUATOR = "OmniGibson 3.9.2 contact replay (replay_relations*.py) @ c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3"
VIDEO_KEY = f"videos/observation.rgb.{CAMERA}"


def task_of(raw_name):
    return int(raw_name.split("_")[1]) // 10000


def find_runs(pattern):
    """(task, raw episode id) -> relations.jsonl of the latest run that finalised it."""
    found = {}
    for run in sorted(HERE.glob(pattern), key=lambda p: p.stat().st_mtime):
        inputs, final = run / "inputs.sha256", run / "results/relations.jsonl"
        if "cpucheck" in run.name or "cpu-" in run.name or not inputs.is_file() or not final.is_file():
            continue
        stem = Path(inputs.read_text().split()[1]).stem
        found[(task_of(stem), int(stem.split("_")[1]))] = final
    return found


def load_relations(path):
    """Header plus {(predicate, a, b): int array over raw rows} from after-step records of the non-`inside` pairs."""
    rows = [json.loads(line) for line in open(path)]
    header, records = rows[0], [r for r in rows[1:] if "raw_row" in r]
    steps = header["steps"]
    pairs = [(p, a, b) for p, a, b in header["names"] if p == "ontop"]
    wanted = {(p, a, b) for _, a, b in pairs for p in PREDICATES}
    labels = {key: np.full(steps, -1, dtype=int) for key in wanted}
    for r in records:
        if not r["after_step"]:
            continue
        for v in r["values"]:
            key = (v["predicate"], v["args"][0], v["args"][1])
            if key in labels:
                labels[key][r["raw_row"]] = int(v["value"])
    for key, arr in labels.items():
        assert (arr >= 0).all(), f"unlabeled rows for {key} in {path}"
    assert sorted({r["raw_row"] for r in records}) == list(range(steps)), path
    return header, pairs, labels


def known_splits():
    """OPEN / INSIDE / state split assignments (they must agree); task 85 is held out."""
    frames = []
    for path in (DATA / "samples.parquet", HERE / "samples.parquet", HERE.parent / "data_state/samples.parquet"):
        if path.is_file():
            frames.append(pd.read_parquet(path, columns=["task_id", "episode_id", "split"]).drop_duplicates())
    both = pd.concat(frames).drop_duplicates()
    clash = both.groupby(["task_id", "episode_id"]).split.nunique()
    assert (clash == 1).all(), f"conflicting split assignments: {clash[clash > 1]}"
    return both.set_index(["task_id", "episode_id"]).split.to_dict()


def build_episode(task, ep, split, depth_meta, relations_path):
    raw_root = HERE if task == 85 else DATA
    raw = raw_root / f"raw/rawdata/task-{task:04d}/episode_{int(ep.raw_episode_id):08d}.hdf5"
    header, pairs, labels = load_relations(relations_path)
    names = list(dict.fromkeys(n for _, a, b in pairs for n in (a, b)))
    with h5py.File(raw) as file:
        data = file["data"]
        scene = json.loads(data.attrs["scene_file"])
        scope = scene["metadata"]["task"]["inst_to_name"]
        registry = scene["state"]["registry"]["object_registry"]
        args = {n: scene["objects_info"]["init_info"][n]["args"] for n in names}
        assert header["objects"].keys() >= set(names)
        for n in names:  # replay and builder must agree on the recorded assets
            assert header["objects"][n]["expected_file_hash"] == args[n]["expected_file_hash"], n
        models = {n: geometry(a["category"], a["model"], a["expected_file_hash"], None) for n, a in args.items()}
        group = max((k for k in data if k.startswith("demo_")), key=lambda k: int(k.split("_")[1]))
        assert group == header["group"], (group, header["group"])
        moving = [n for n in names if n in registry]
        static = [n for n in names if n not in registry]
        pose_rows, _, _ = extract_poses(data[group], moving, registry, scope["agent.n.01_1"])
    length, steps = int(ep.length), len(pose_rows)
    assert steps == header["steps"] and length + ROW_OFFSET <= steps
    poses = dict(zip(moving, pose_rows.transpose(1, 0, 2)))
    pose_source = dict.fromkeys(moving, "recorded_root_pose")
    for n in static:  # fixed objects that are not serialized: root pose from the matching named partial-room template
        assert args[n]["fixed_base"], n
        init = scene["init_info"]["args"]
        template = ASSETS / f"2026-challenge-task-instances/scenes/{init['scene_model']}/json/{init['scene_instance']}-partial_rooms.json"
        source = json.loads(template.read_text())
        assert source["versions"]["behavior-1k-assets"] == scene["versions"]["behavior-1k-assets"]
        t_args = source["objects_info"]["init_info"][n]["args"]
        assert t_args["expected_file_hash"] == args[n]["expected_file_hash"]
        np.testing.assert_allclose(t_args["scale"], args[n]["scale"], rtol=0, atol=1e-5)
        root = source["state"]["registry"]["object_registry"][n]["root_link"]
        poses[n] = np.broadcast_to(np.r_[root["pos"], root["ori"]], (steps, 7))
        pose_source[n] = str(template)
    scales = {n: np.asarray(a["scale"]) for n, a in args.items()}
    bounds = {n: models[n][2] * scales[n] for n in names}
    boxes = {n: np.where(CORNERS, bounds[n][1], bounds[n][0]) for n in names}

    camera_key = f"observation.robot2cam_pose.{CAMERA}"
    tab = pd.read_parquet(ep.data_path, columns=["episode_index", "frame_index", camera_key])
    tab = tab[tab.episode_index == ep.episode_index].sort_values("frame_index")
    np.testing.assert_array_equal(tab.frame_index, np.arange(length))
    camera = np.stack(tab[camera_key].values)
    state, _ = load_state(ep.state_path)
    base = state["base_pose"]
    skills = skill_at(length, json.loads(Path(ep.ann_path).read_text()))

    candidates = {}
    for _, a, b in pairs:
        transitions = sorted({int(t) for p in PREDICATES for t in np.flatnonzero(np.diff(labels[(p, a, b)])) + 1})
        frames = set(range(15, length, 15))
        for flip in transitions:
            frames.update(range(max(ALIGNMENT_BAND, flip - ROW_OFFSET - 30), min(length, flip - ROW_OFFSET + 31), 3))
        for f in sorted(frames):
            r = f + ROW_OFFSET
            projections = [project_box(to_camera(boxes[n], poses[n][r], base[r], camera[f])) for n in (a, b)]
            if any(p is None for p in projections):
                continue
            box_a, box_b = np.asarray(projections)
            clipped = np.clip(projections, 0, 720)
            if np.any(clipped[:, 2:] - clipped[:, :2] < np.array([[8, 8], [20, 20]])):
                continue
            crop = crop_from_raw(np.r_[np.minimum(box_a[:2], box_b[:2]), np.maximum(box_a[2:], box_b[2:])])
            candidates.setdefault(f, []).append((a, b, box_a, box_b, crop))
    if not candidates:
        return
    depth_path = raw_root / f"raw/demos/{DKEY}/chunk-{task:03d}/file-{int(depth_meta[f'{DKEY}/file_index']):03d}.mp4"
    dstart = int(round(depth_meta[f"{DKEY}/from_timestamp"] * 30))
    for f, depth in depth_frames(depth_path, dstart, sorted(candidates)):
        r = f + ROW_OFFSET
        for a, b, box_a, box_b, crop in candidates[f]:
            n_a, hits_a = depth_evidence(depth, box_a, poses[a][r], base[r], camera[f], bounds[a], True)
            n_b, hits_b = depth_evidence(depth, box_b, poses[b][r], base[r], camera[f], bounds[b], False)
            not_visible = hits_a < max(4, 0.25 * n_a) or hits_b < max(5, 0.15 * n_b)
            ca, cb = (NAMES.get(args[n]["category"], args[n]["category"]) for n in (a, b))
            for predicate, phrase in PREDICATES.items():
                arr = labels[(predicate, a, b)]
                window = arr[max(0, r - ALIGNMENT_BAND):r + ALIGNMENT_BAND + 1]
                flags = []
                if np.any(window != arr[r]):
                    flags.append("offset_ambiguous")
                if np.count_nonzero(np.diff(window)) >= 2:
                    flags.append("flicker")
                if not_visible:
                    flags.append("not_visible")
                sample_id = f"{predicate}-{int(ep.episode_index)}-{f}-{a}-{b}"
                row = dict(sample_id=sample_id, task_id=task, task_name=ep.task_name, scene=ep.scene,
                           episode_id=int(ep.episode_index), frame=int(ep.video_start) + f, camera="head",
                           video_path=str(Path(ep.video_path).resolve()),
                           crop_x0=int(crop[0]), crop_y0=int(crop[1]), crop_x1=int(crop[2]), crop_y1=int(crop[3]),
                           crop_source="sim_projected", predicate=predicate, args=f"{a},{b}",
                           object_category=f"{ca},{cb}",
                           query_text=f"the {ca.replace('_', ' ')} {phrase} the {cb.replace('_', ' ')}",
                           label=int(arr[r]), flags="|".join(flags), t_seconds=f / 30,
                           phase_name=str(skills[f]), split=split)
                extra = dict(sample_id=sample_id, role="target", raw_episode_id=int(ep.raw_episode_id), raw_row=r,
                             frame_in_episode=f, label_replay=int(arr[r]),
                             window_true_frac=float(window.mean()), needs_visual_check=bool(task == 70 and "chicken" in args[a]["category"]), item_depth_hits=hits_a, item_depth_rays=n_a,
                             container_depth_hits=hits_b, container_depth_rays=n_b, visible=not not_visible,
                             asset_a_md5=args[a]["expected_file_hash"], asset_b_md5=args[b]["expected_file_hash"],
                             model_a=args[a]["model"], model_b=args[b]["model"], evaluator=EVALUATOR,
                             relations_file=str(relations_path), pose_source_a=pose_source[a], pose_source_b=pose_source[b],
                             recording_versions=json.dumps(scene["versions"], sort_keys=True))
                yield row, extra


def process_episode(job):
    task, ep, split, meta, path = job
    rows = list(build_episode(task, ep, split, meta, path))
    print(json.dumps(dict(task=task, episode=int(ep.episode_index), raw=int(ep.raw_episode_id), split=split,
                          relations=str(path), samples=len(rows))), flush=True)
    return rows


def episode_table(task):
    vkey = VIDEO_KEY
    if task == 85:
        meta = pd.read_parquet(D85 / "meta/episodes/chunk-085/file-000.parquet").set_index("episode_index")
        data = meta.reset_index().sort_values("episode_index").head(4).copy()
        data["video_path"] = [str(D85 / f"{vkey}/chunk-085/file-{int(i):03d}.mp4") for i in data[f"{vkey}/file_index"]]
        data["video_start"] = np.rint(data[f"{vkey}/from_timestamp"] * 30).astype(int)
        data["data_path"] = [str(D85 / f"data/chunk-085/file-{int(i):03d}.parquet") for i in data["data/file_index"]]
        data["ann_path"] = [str(D85 / location) for location in data.annotation_path]
        data["state_path"] = [HERE / f"task85_states/{int(i):08d}.npz" for i in data.raw_episode_id]
        data["task_name"], data["scene"] = TASK85, "restaurant_diner"
    else:
        meta = pd.read_parquet(DATA / "raw/demos" / f"meta/episodes/chunk-{task:03d}/file-000.parquet").set_index("episode_index")
        data = episodes(task)
        data["task_name"], data["scene"] = TASKS[task][:2]
    return data, meta


def mark_conflicting_referents(samples, extra):
    """Sidecar column: another item of the same frame/predicate/container has the opposite known label and a crop that overlaps >50%.
    Labels are not changed; the query text ('the plate ...') cannot name which of two similar items is meant."""
    frame = samples[["episode_id", "frame", "predicate", "args", "label", "crop_x0", "crop_y0", "crop_x1", "crop_y1"]].copy()
    frame["container"] = frame.args.str.split(",").str[1]
    conflict = pd.Series(False, index=samples.index)
    for _, group in frame[frame.label >= 0].groupby(["episode_id", "frame", "predicate", "container"]):
        if len(group) < 2 or group.label.nunique() < 2:
            continue
        boxes = group[["crop_x0", "crop_y0", "crop_x1", "crop_y1"]].to_numpy(dtype=float)
        for i, (idx, row) in enumerate(group.iterrows()):
            for j in range(len(group)):
                if group.label.iloc[j] == row.label:
                    continue
                a, b = boxes[i], boxes[j]
                w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
                inter = max(0, w) * max(0, h)
                union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
                if inter / union > 0.5:
                    conflict[idx] = True
    extra["conflicting_referent"] = conflict.to_numpy()
    joined = samples["flags"].str.cat(pd.Series("conflicting_referent", index=samples.index), sep="|")
    samples["flags"] = samples["flags"].where(~conflict, joined).str.strip("|")


def main():
    out = Path(sys.argv[1])
    tasks = [int(t) for t in sys.argv[sys.argv.index("--tasks") + 1:] if t.isdigit()] if "--tasks" in sys.argv else [70, 85]
    tasks = [t for t in tasks if t in (67, 70, 85)]
    pattern = sys.argv[sys.argv.index("--runs-glob") + 1] if "--runs-glob" in sys.argv else "replay-*"
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 3
    runs = find_runs(pattern)
    splits = known_splits()
    out.mkdir(exist_ok=False)
    jobs, used = [], {}
    for task in tasks:
        data, meta = episode_table(task)
        for ep in data.itertuples():
            key = (task, int(ep.raw_episode_id))
            if key not in runs:
                print(f"SKIP task {task} episode {ep.episode_index} raw {ep.raw_episode_id}: no finished relations.jsonl", flush=True)
                continue
            split = "test_heldout_task" if task == 85 else splits[(task, int(ep.episode_index))]
            if task == 85:
                assert splits.get((task, int(ep.episode_index)), split) == split
            used[f"{key[0]}:{key[1]}"] = str(runs[key])
            jobs.append((task, SimpleNamespace(**ep._asdict()), split, meta.loc[ep.episode_index], runs[key]))
    with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as executor:
        groups = list(executor.map(process_episode, jobs))
    rows, extras = zip(*(sample for batch in groups for sample in batch))
    samples, extra = pd.DataFrame(rows, columns=README_COLS), pd.DataFrame(extras)
    assert (samples.label >= 0).all()
    assert samples.sample_id.is_unique and samples.sample_id.equals(extra.sample_id)
    assert (samples.groupby(["task_id", "episode_id"]).split.nunique() == 1).all()
    assert (samples.loc[samples.task_id == 85, "split"] == "test_heldout_task").all()
    mark_conflicting_referents(samples, extra)
    samples.to_parquet(out / "samples.parquet", index=False)
    extra.to_parquet(out / "samples_extra.parquet", index=False)
    (out / "relations_used.json").write_text(json.dumps(used, indent=1))
    print(samples.groupby(["task_id", "predicate", "split", "label"]).size().to_string())


if __name__ == "__main__":
    main()
