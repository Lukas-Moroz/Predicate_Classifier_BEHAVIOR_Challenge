"""Build ontop/nextto/touching/under samples for Task 67 from contact-replay labels (relations.jsonl).

Written by Claude (2026-12-01) as a thin variant of build_inside.py: same frame<->raw-row offset (-2), same sampling cadence
(2 Hz stable, 10 Hz within +-30 frames of a label change), same +-5 raw-row alignment band (-> label -1), same crop
projection, same depth-based visibility check, same OPEN-derived episode splits. Labels come from the replay, not geometry.
Usage: build_relational.py OUT_DIR [--runs-glob 'replay-*'] ; run with the `pyusd` container array from DATA_REPORT.md.
"""
import json
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

import build_inside as B
from build_inside import (ALIGNMENT_BAND, ASSETS, CORNERS, DATA, HERE, MARGIN_M, NAMES, ROW_OFFSET, depth_evidence,
                          depth_frames, geometry)
from common import CAMERA, TASKS, episodes, load_state, project_box, to_camera, crop_from_raw
from assemble import README_COLS
from build_candidates import skill_at
from occlusion_depth import DKEY
from probe_task67 import extract_poses

TASK = 67
PLATES = ["plate_232", "plate_233"]
SINK = "drop_in_sink_awvzkn_0"
PREDICATES = {"ontop": "is on top of", "nextto": "is next to", "touching": "is touching", "under": "is under"}
EVALUATOR = "OmniGibson 3.9.2 contact replay (replay_relations.py) @ c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3"


def find_runs(pattern):
    """episode raw id -> (run dir, relations.jsonl). Prefers the latest run that finalised relations.jsonl."""
    found = {}
    for run in sorted(HERE.glob(pattern), key=lambda p: p.stat().st_mtime):
        inputs, final = run / "inputs.sha256", run / "results/relations.jsonl"
        if not inputs.is_file() or not final.is_file():
            continue
        episode = Path(inputs.read_text().split()[1]).stem  # episode_00670010
        found[int(episode.split("_")[1])] = (run, final)
    return found


def load_labels(path, steps):
    rows = [json.loads(line) for line in open(path)]
    header, records = rows[0], [r for r in rows[1:] if "raw_row" in r]
    assert header["steps"] == steps, (header["steps"], steps)
    labels = {(p, pl): np.full(steps, -1, dtype=int) for p in PREDICATES for pl in PLATES}
    for r in records:
        if not r["after_step"]:
            continue
        for v in r["values"]:
            if v["predicate"] in PREDICATES and v["args"][0] in labels_plates(v) and v["args"][1] == SINK:
                labels[(v["predicate"], v["args"][0])][r["raw_row"]] = int(v["value"])
    for key, arr in labels.items():
        assert (arr >= 0).all(), f"unlabeled rows for {key}"
    return labels, header


def labels_plates(_):
    return PLATES


def build_episode(ep, split, depth_meta, relations_path):
    raw = DATA / f"raw/rawdata/task-{TASK:04d}/episode_{int(ep.raw_episode_id):08d}.hdf5"
    with h5py.File(raw) as file:
        data = file["data"]
        scene = json.loads(data.attrs["scene_file"])
        scope = scene["metadata"]["task"]["inst_to_name"]
        registry = scene["state"]["registry"]["object_registry"]
        specs = scene["objects_info"]["init_info"]
        names = PLATES + [SINK]
        args = {n: specs[n]["args"] for n in names}
        models = {n: geometry(a["category"], a["model"], a["expected_file_hash"], n == SINK and None)
                  for n, a in args.items()}
        group = max((k for k in data if k.startswith("demo_")), key=lambda k: int(k.split("_")[1]))
        assert SINK not in registry  # fixed sink is not serialized; root pose comes from the scene template
        pose_rows, updates, rejects = extract_poses(data[group], PLATES, registry, scope["agent.n.01_1"])
    length = int(ep.length)
    steps = len(pose_rows)
    assert length + ROW_OFFSET <= steps
    poses = dict(zip(PLATES, pose_rows.transpose(1, 0, 2)))
    init = scene["init_info"]["args"]
    template = ASSETS / f"2026-challenge-task-instances/scenes/{init['scene_model']}/json/{init['scene_instance']}-partial_rooms.json"
    source = json.loads(template.read_text())
    assert source["versions"]["behavior-1k-assets"] == scene["versions"]["behavior-1k-assets"]
    t_args = source["objects_info"]["init_info"][SINK]["args"]
    assert t_args["expected_file_hash"] == args[SINK]["expected_file_hash"]
    np.testing.assert_allclose(t_args["scale"], args[SINK]["scale"], rtol=0, atol=1e-5)
    root = source["state"]["registry"]["object_registry"][SINK]["root_link"]
    poses[SINK] = np.broadcast_to(np.r_[root["pos"], root["ori"]], (steps, 7))
    scales = {n: np.asarray(a["scale"]) for n, a in args.items()}
    bounds = {n: models[n][2] * scales[n] for n in names}
    boxes = {n: np.where(CORNERS, bounds[n][1], bounds[n][0]) for n in names}

    labels, _ = load_labels(relations_path, steps)
    camera_key = f"observation.robot2cam_pose.{CAMERA}"
    tab = pd.read_parquet(ep.data_path, columns=["episode_index", "frame_index", camera_key])
    tab = tab[tab.episode_index == ep.episode_index].sort_values("frame_index")
    np.testing.assert_array_equal(tab.frame_index, np.arange(length))
    camera = np.stack(tab[camera_key].values)
    state, _ = load_state(ep.state_path)
    base = state["base_pose"]
    skills = skill_at(length, json.loads(Path(ep.ann_path).read_text()))

    candidates = {}
    for plate in PLATES:
        transitions = sorted({int(t) for p in PREDICATES for t in np.flatnonzero(np.diff(labels[(p, plate)])) + 1})
        frames = set(range(15, length, 15))
        for flip in transitions:
            frames.update(range(max(ALIGNMENT_BAND, flip - ROW_OFFSET - 30), min(length, flip - ROW_OFFSET + 31), 3))
        for f in sorted(frames):
            r = f + ROW_OFFSET
            projections = [project_box(to_camera(boxes[n], poses[n][r], base[r], camera[f])) for n in (plate, SINK)]
            if any(p is None for p in projections):
                continue
            box_a, box_b = np.asarray(projections)
            clipped = np.clip(projections, 0, 720)
            if np.any(clipped[:, 2:] - clipped[:, :2] < np.array([[8, 8], [20, 20]])):
                continue
            crop = crop_from_raw(np.r_[np.minimum(box_a[:2], box_b[:2]), np.maximum(box_a[2:], box_b[2:])])
            candidates.setdefault(f, []).append((plate, box_a, box_b, crop))
    if not candidates:
        return
    depth_path = DATA / f"raw/demos/{DKEY}/chunk-{TASK:03d}/file-{int(depth_meta[f'{DKEY}/file_index']):03d}.mp4"
    dstart = int(round(depth_meta[f"{DKEY}/from_timestamp"] * 30))
    for f, depth in depth_frames(depth_path, dstart, sorted(candidates)):
        r = f + ROW_OFFSET
        for plate, box_a, box_b, crop in candidates[f]:
            n_a, hits_a = depth_evidence(depth, box_a, poses[plate][r], base[r], camera[f], bounds[plate], True)
            n_b, hits_b = depth_evidence(depth, box_b, poses[SINK][r], base[r], camera[f], bounds[SINK], False)
            not_visible = hits_a < max(4, 0.25 * n_a) or hits_b < max(5, 0.15 * n_b)
            ca, cb = (NAMES.get(args[n]["category"], args[n]["category"]) for n in (plate, SINK))
            for predicate, phrase in PREDICATES.items():
                arr = labels[(predicate, plate)]
                flags = []
                if np.any(arr[max(0, r - ALIGNMENT_BAND):r + ALIGNMENT_BAND + 1] != arr[r]):
                    flags.append("offset_uncertain")
                if not_visible:
                    flags.append("not_visible")
                sample_id = f"{predicate}-{int(ep.episode_index)}-{f}-{plate}-{SINK}"
                row = dict(sample_id=sample_id, task_id=TASK, task_name=ep.task_name, scene=ep.scene,
                           episode_id=int(ep.episode_index), frame=int(ep.video_start) + f, camera="head",
                           video_path=str(Path(ep.video_path).resolve()),
                           crop_x0=int(crop[0]), crop_y0=int(crop[1]), crop_x1=int(crop[2]), crop_y1=int(crop[3]),
                           crop_source="sim_projected", predicate=predicate, args=f"{plate},{SINK}",
                           object_category=f"{ca},{cb}",
                           query_text=f"the {ca.replace('_', ' ')} {phrase} the {cb.replace('_', ' ')}",
                           label=-1 if flags else int(arr[r]), flags="|".join(flags), t_seconds=f / 30,
                           phase_name=str(skills[f]), split=split)
                extra = dict(sample_id=sample_id, role="target", raw_episode_id=int(ep.raw_episode_id), raw_row=r,
                             frame_in_episode=f, label_replay=int(arr[r]), item_depth_hits=hits_a, item_depth_rays=n_a,
                             container_depth_hits=hits_b, container_depth_rays=n_b, visible=not not_visible,
                             asset_a_md5=args[plate]["expected_file_hash"], asset_b_md5=args[SINK]["expected_file_hash"],
                             model_a=args[plate]["model"], model_b=args[SINK]["model"], evaluator=EVALUATOR,
                             relations_file=str(relations_path), pose_source_b=str(template),
                             recording_versions=json.dumps(scene["versions"], sort_keys=True))
                yield row, extra


def main():
    out = Path(sys.argv[1])
    pattern = sys.argv[sys.argv.index("--runs-glob") + 1] if "--runs-glob" in sys.argv else "replay-*"
    runs = find_runs(pattern)
    out.mkdir(exist_ok=False)
    split_map = pd.read_parquet(DATA / "samples.parquet", columns=["task_id", "episode_id", "split"]).drop_duplicates()
    splits = split_map.set_index(["task_id", "episode_id"]).split
    meta = pd.read_parquet(DATA / "raw/demos" / f"meta/episodes/chunk-{TASK:03d}/file-000.parquet").set_index("episode_index")
    data = episodes(TASK)
    data["task_name"], data["scene"] = TASKS[TASK][:2]
    rows, extras, used = [], [], {}
    for ep in data.itertuples():
        if int(ep.raw_episode_id) not in runs:
            print(f"SKIP episode {ep.episode_index} raw {ep.raw_episode_id}: no finished relations.jsonl", flush=True)
            continue
        run, final = runs[int(ep.raw_episode_id)]
        used[int(ep.raw_episode_id)] = str(final)
        batch = list(build_episode(ep, splits.loc[(TASK, ep.episode_index)], meta.loc[ep.episode_index], final))
        print(json.dumps(dict(episode=int(ep.episode_index), raw=int(ep.raw_episode_id), run=run.name,
                              split=splits.loc[(TASK, ep.episode_index)], samples=len(batch))), flush=True)
        for row, extra in batch:
            rows.append(row)
            extras.append(extra)
    samples, extra = pd.DataFrame(rows, columns=README_COLS), pd.DataFrame(extras)
    assert samples.sample_id.is_unique and samples.sample_id.equals(extra.sample_id)
    assert (samples.groupby(["task_id", "episode_id"]).split.nunique() == 1).all()
    samples.to_parquet(out / "samples.parquet", index=False)
    extra.to_parquet(out / "samples_extra.parquet", index=False)
    (out / "relations_used.json").write_text(json.dumps(used, indent=1))
    print(samples.groupby(["predicate", "split", "label"]).size().to_string())


if __name__ == "__main__":
    main()
