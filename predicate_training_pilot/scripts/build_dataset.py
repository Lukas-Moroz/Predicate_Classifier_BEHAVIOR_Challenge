"""Join simulator-state labels (from extract_state_labels.py) with published head-camera RGB frames.

Frame mapping (verified in evidence/alignment_proprio.jsonl, all 10 episodes): published frame i ~ raw state row
i-1 (row 0 for i = 0). Every STRIDE-th published frame is kept; images are resized to SIZE x SIZE (INTER_AREA).

Per-frame record: episode ids, published frame index + timestamp, raw row, OPEN labels for both scene cabinets,
per-door openness fraction, asset-limit sensitivity flag, serialization provenance, annotated skill at the frame,
and a frustum-only visibility proxy for the target cabinet (projected bbox; no occlusion reasoning).

Usage: build_dataset.py PILOT_EPISODES_CSV META_EPISODES PARQUET VIDEO ANNOT_DIR RAW_DIR LABEL_DIR LIMITS META_JSON OUT_DIR
"""
import hashlib
import json
import sys

import av
import cv2
import h5py
import numpy as np
import pandas as pd

STRIDE, SIZE = 3, 128
K_HEAD = np.array([[306.0, 0.0, 360.0], [0.0, 306.0, 360.0], [0.0, 0.0, 1.0]])  # eval_utils.CAMERA_INTRINSICS
W_HEAD = 720
TARGET, OTHER = "top_cabinet_tynnnw_1", "top_cabinet_tynnnw_0"
F_OPEN = 0.05


def uuid(name):
    return int(np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)))


def quat2mat(q):  # xyzw (OmniGibson convention)
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def euler_chain(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


def mat2quat(R):  # -> xyzw
    w = np.sqrt(max(1e-12, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    return np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])


RX_PI = np.diag([1.0, -1.0, -1.0])  # euler2mat([pi, 0, 0]) as in eval/utils/obs_utils.depth_to_pcd


def robot_base_poses(raw_path):
    h = h5py.File(raw_path, "r")
    group = "demo_%d" % max(int(k.split("_", 1)[1]) for k in h["data"].keys() if k.startswith("demo_"))
    S, sizes = h[f"data/{group}/state"][()], h[f"data/{group}/state_size"][()]
    u = np.float32(uuid("robot_r1"))
    P = np.zeros((len(S), 7))
    for t in range(len(S)):
        row = S[t, : sizes[t]]
        idx = [i for i in np.nonzero(row == u)[0] if row[i + 1] in (0.0, 1.0)
               and abs(np.linalg.norm(row[i + 5:i + 9]) - 1) < 1e-3]
        assert len(idx) == 1
        i = idx[0]
        # R1Pro is a holonomic-base robot: root link is a fixed virtual link and the base pose is carried by the
        # six virtual joints base_footprint_{x,y,z,rx,ry,rz} (robot.py base_idx / get_position_orientation).
        # Assumption (validated by projection overlays, evidence/visibility_overlays_*.jpg): they are joint_pos[0:6],
        # axes aligned with the root frame, chain order x, y, z, rx, ry, rz.
        root_p, root_R = row[i + 2:i + 5], quat2mat(row[i + 5:i + 9])
        x, y, z, rx, ry, rz = row[i + 15:i + 21]
        R = root_R @ euler_chain(rx, ry, rz)
        P[t, :3] = root_p + root_R @ np.array([x, y, z])
        P[t, 3:] = mat2quat(R)
    sc = json.loads(h["data"].attrs["scene_file"])
    return P, sc


def bbox_corners_world(pose, meta, scale):
    ext = np.array(meta["bbox_size"]) * scale
    ctr_local = -scale * np.array(meta["base_link_offset"])
    signs = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
    local = ctr_local + 0.5 * signs * ext
    return pose[:3] + local @ quat2mat(pose[3:]).T


def visibility(corners_w, base_pose, cam_rel):
    Rb, tb = quat2mat(base_pose[3:]), base_pose[:3]
    Mc, tc = quat2mat(cam_rel[3:]) @ RX_PI, cam_rel[:3]
    p_base = (corners_w - tb) @ Rb
    p_cam = (p_base - tc) @ Mc
    ctr = p_cam.mean(0)
    z = p_cam[:, 2]
    if (z <= 0.05).all():
        return 0.0, False, float(ctr[2])
    pc = p_cam[z > 0.05]
    uv = (pc[:, :2] / pc[:, 2:3]) * K_HEAD[0, 0] + K_HEAD[0, 2]
    x0, y0 = uv.min(0)
    x1, y1 = uv.max(0)
    area = max(x1 - x0, 1e-6) * max(y1 - y0, 1e-6)
    ix = max(0.0, min(x1, W_HEAD) - max(x0, 0.0)) * max(0.0, min(y1, W_HEAD) - max(y0, 0.0))
    ctr_in = ctr[2] > 0.05 and 0 <= ctr[0] / ctr[2] * 306 + 360 < W_HEAD and 0 <= ctr[1] / ctr[2] * 306 + 360 < W_HEAD
    return float(ix / area), bool(ctr_in), float(ctr[2])


def skill_at(frames, ann):
    desc = np.array([""] * len(frames), dtype=object)
    idx = np.full(len(frames), -1)
    for s in ann["skill_annotation"]:
        fd = s["frame_duration"]
        spans = fd if isinstance(fd[0], list) else [fd]
        for a, b in spans:
            m = (frames >= a) & (frames < b)
            desc[m] = "|".join(s["skill_description"])
            idx[m] = s["skill_idx"]
    return idx, desc


def main(pilot_csv, meta_eps, parquet, video, ann_dir, raw_dir, label_dir, limits_path, meta_json, out_dir):
    pilot = pd.read_csv(pilot_csv)
    eps = pd.read_parquet(meta_eps).set_index("episode_index").loc[pilot.episode_index]
    vkey = "videos/observation.rgb.zed_link_camera_0"
    assert (eps[f"{vkey}/file_index"] == eps[f"{vkey}/file_index"].iloc[0]).all()
    pq = pd.read_parquet(parquet, columns=["episode_index", "frame_index", "timestamp",
                                           "observation.robot2cam_pose.zed_link_camera_0"])
    lim = json.load(open(limits_path))["tynnnw"]["joints"]
    lo = np.array([j["lower_rad"] for j in lim])
    hi = np.array([j["upper_rad"] for j in lim])
    meta_obj = json.load(open(meta_json))

    # decide sampled frames per episode, as global video frame numbers
    starts = np.round(eps[f"{vkey}/from_timestamp"].values * 30).astype(int)
    want = {}
    for (ep, row), g0 in zip(eps.iterrows(), starts):
        for f in range(0, int(row.length), STRIDE):
            want[g0 + f] = (ep, f)
    imgs = {ep: [] for ep in eps.index}
    c = av.open(video)
    s = c.streams.video[0]
    s.thread_type = "AUTO"
    n = 0
    for fr in c.decode(s):
        assert fr.pts == n * 512, (n, fr.pts)  # 15360/30 ticks per frame: constant frame rate, no gaps
        if n in want:
            img = cv2.resize(fr.to_ndarray(format="rgb24"), (SIZE, SIZE), interpolation=cv2.INTER_AREA)
            imgs[want[n][0]].append(img)
        n += 1
    assert n == int(eps.length.sum()) or n >= starts[-1] + eps.length.iloc[-1], "video shorter than episodes"

    rows = []
    for ep, row in eps.iterrows():
        rid = int(row.raw_episode_id)
        L = np.load(f"{label_dir}/labels_{rid:08d}.npz")
        T = int(L["T"])
        frames = np.arange(0, int(row.length), STRIDE)
        assert len(imgs[ep]) == len(frames)
        np.save(f"{out_dir}/frames_{rid:08d}.npy", np.stack(imgs[ep]))
        r = np.maximum(frames - 1, 0)
        assert r.max() < T
        base, sc = robot_base_poses(f"{raw_dir}/episode_{rid:08d}.hdf5")
        scale = np.array(sc["objects_info"]["init_info"][TARGET]["args"]["scale"])
        cab_pose = L[f"pose/{TARGET}"]
        d = pq[pq.episode_index == ep].set_index("frame_index").loc[frames]
        cam = np.stack(d["observation.robot2cam_pose.zed_link_camera_0"].values)
        vis = [visibility(bbox_corners_world(cab_pose[ri], meta_obj, scale), base[ri], cam[k]) for k, ri in enumerate(r)]
        jp = L[f"joint_pos/{TARGET}"][r]
        open_lo = (jp > lo + F_OPEN * (0.8 * hi - lo)).any(1)  # if true upper limit were 20% smaller
        open_hi = (jp > lo + F_OPEN * (1.2 * hi - lo)).any(1)  # ... or 20% larger
        ann = json.load(open(f"{ann_dir}/episode_{rid:08d}.json"))
        sk_idx, sk_desc = skill_at(frames, ann)
        rows.append(pd.DataFrame({
            "episode_index": ep, "raw_episode_id": rid, "task_instance_id": int(row.task_instance_id),
            "frame_index": frames, "timestamp": d["timestamp"].values, "raw_row": r, "img_idx": np.arange(len(frames)),
            "open_target": L[f"open/{TARGET}"][r], "open_other": L[f"open/{OTHER}"][r],
            "open_frac_left": L[f"open_frac/{TARGET}"][r, 0], "open_frac_right": L[f"open_frac/{TARGET}"][r, 1],
            "label_limit_sensitive": open_lo != open_hi,
            "target_serialized_this_row": L[f"present/{TARGET}"][r], "target_last_serialized_row": L[f"last_row/{TARGET}"][r],
            "vis_bbox_frac_in_image": [v[0] for v in vis], "vis_center_in_image": [v[1] for v in vis],
            "vis_center_depth_m": [v[2] for v in vis],
            "skill_idx": sk_idx, "skill": sk_desc,
            "annotation_valid_start": ann["meta_data"]["valid_duration"][0],
            "annotation_valid_end": ann["meta_data"]["valid_duration"][1],
        }))
        print(ep, rid, len(frames), "open frac", rows[-1].open_target.mean().round(3),
              "vis(center in img) frac", rows[-1].vis_center_in_image.mean().round(3),
              "limit-sensitive frames", int(rows[-1].label_limit_sensitive.sum()))
    df = pd.concat(rows, ignore_index=True)
    df.to_parquet(f"{out_dir}/index.parquet")
    print("total frames", len(df), "open", int(df.open_target.sum()))


if __name__ == "__main__":
    main(*sys.argv[1:11])
