"""Compare head-depth support for Task 67 item poses across candidate raw-row offsets."""
import json
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from build_inside import CORNERS, DATA, depth_evidence, depth_frames, geometry
from common import CAMERA, episodes, project_box, to_camera
from occlusion_depth import DKEY
from probe_task67 import INSTANCES, extract_poses


def main():
    ep = episodes(67, 1).iloc[0]
    with h5py.File(DATA / f"raw/rawdata/task-0067/episode_{int(ep.raw_episode_id):08d}.hdf5") as raw:
        data = raw["data"]
        scene = json.loads(data.attrs["scene_file"])
        name = scene["metadata"]["task"]["inst_to_name"][INSTANCES[0]]
        args = scene["objects_info"]["init_info"][name]["args"]
        registry = scene["state"]["registry"]["object_registry"]
        group = max(data, key=lambda k: int(k.split("_")[-1]))
        pose, _, _ = extract_poses(data[group], [name], registry)
    pose = pose[:, 0]
    _, _, bounds = geometry(args["category"], args["model"], args["expected_file_hash"])
    bounds = bounds * args["scale"]
    corners = np.where(CORNERS, bounds[1], bounds[0])
    base = np.load(ep.state_path)["base_pose"]
    key = f"observation.robot2cam_pose.{CAMERA}"
    cameras = pd.read_parquet(ep.data_path, columns=["episode_index", "frame_index", key])
    cameras = cameras[cameras.episode_index == ep.episode_index].sort_values("frame_index")
    np.testing.assert_array_equal(cameras.frame_index, np.arange(int(ep.length)))
    camera = np.stack(cameras[key])
    meta = pd.read_parquet(DATA / "raw/demos/meta/episodes/chunk-067/file-000.parquet").set_index("episode_index")
    meta = meta.loc[ep.episode_index]
    depth = DATA / f"raw/demos/{DKEY}/chunk-067/file-{int(meta[f'{DKEY}/file_index']):03d}.mp4"
    start = int(round(meta[f"{DKEY}/from_timestamp"] * 30))
    skills = json.loads(Path(ep.ann_path).read_text())["skill_annotation"]
    lo, hi = next(s["frame_duration"] for s in skills if s["skill_description"] == ["place in"]
                  and ["tupperware", "fridge"] in s["object_id"])
    scores = []
    shifts = range(-5, 6)
    for f, measured in depth_frames(depth, start, list(range(lo, hi, 3))):
        support = []
        for s in shifts:
            r = f + s
            projected = project_box(to_camera(corners, pose[r], base[r], camera[f]))
            if projected is None:
                break
            rays, hits = depth_evidence(measured, projected, pose[r], base[r], camera[f], bounds, True)
            if rays < 4:
                break
            support.append(hits / rays)
        if len(support) == len(shifts) and max(support) >= 0.25:
            scores.append(support)
    means = np.asarray(scores).mean(axis=0)
    print(json.dumps(dict(raw_episode=int(ep.raw_episode_id), raw_pose_source=group, announced_interval=[lo, hi],
                          sample_count=len(scores), score_by_offset=dict(zip(shifts, means.tolist())),
                          best_offset=int(np.argmax(means)) + shifts.start)))


if __name__ == "__main__":
    main()
