"""Independent frame<->state offset check using the CABINET (not the robot).

Hypothesis H_k: published frame f shows raw state row f + k. For every frame f in windows around door motion,
D(f) = mean |I_f - I_{f-1}| inside the projected target-cabinet bbox (full 720x720 head RGB, grayscale), and
M_k(f) = sum_doors |q[f+k] - q[f-1+k]| from the serialized cabinet joint positions. The k maximising
corr(D, M_k) is reported per episode. Robot-arm motion inside the ROI is a confound common to all k.
Also reports the first visible door-motion frame vs the first joint-motion row for each opening event.

Usage: check_visual_offset.py PILOT_CSV META_EPISODES PARQUET VIDEO RAW_DIR LABEL_DIR META_JSON OUT_JSONL
"""
import json
import sys

import av
import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from build_dataset import RX_PI, TARGET, bbox_corners_world, quat2mat, robot_base_poses  # noqa: E402

KS = list(range(-5, 6))
PAD = 90  # frames around motion


def roi(corners_w, base, cam):
    pc = ((corners_w - base[:3]) @ quat2mat(base[3:]) - cam[:3]) @ (quat2mat(cam[3:]) @ RX_PI)
    if (pc[:, 2] <= 0.05).any():
        return None
    uv = pc[:, :2] / pc[:, 2:3] * 306 + 360
    x0, y0 = np.clip(uv.min(0), 0, 720).astype(int)
    x1, y1 = np.clip(uv.max(0), 0, 720).astype(int)
    if (x1 - x0) < 20 or (y1 - y0) < 20:
        return None
    return x0, y0, x1, y1


def main(pilot_csv, meta_eps, parquet, video, raw_dir, label_dir, meta_json, out):
    pilot = pd.read_csv(pilot_csv)
    eps = pd.read_parquet(meta_eps).set_index("episode_index").loc[pilot.episode_index]
    vkey = "videos/observation.rgb.zed_link_camera_0"
    pq = pd.read_parquet(parquet, columns=["episode_index", "frame_index", "observation.robot2cam_pose.zed_link_camera_0"])
    meta = json.load(open(meta_json))
    plan = {}  # global video frame -> (ep, f)
    ctx = {}
    for ep, row in eps.iterrows():
        rid = int(row.raw_episode_id)
        L = np.load(f"{label_dir}/labels_{rid:08d}.npz")
        q = L[f"joint_pos/{TARGET}"].astype(np.float64)
        dq = np.abs(np.diff(q, axis=0)).sum(1)
        moving = np.nonzero(dq > 5e-3)[0]
        frames = set()
        for m in moving:
            frames.update(range(max(m - PAD, 6), min(m + PAD, int(row.length) - 6)))
        base, sc = robot_base_poses(f"{raw_dir}/episode_{rid:08d}.hdf5")
        scale = np.array(sc["objects_info"]["init_info"][TARGET]["args"]["scale"])
        d = pq[pq.episode_index == ep].set_index("frame_index")
        cams = np.stack(d["observation.robot2cam_pose.zed_link_camera_0"].values)
        g0 = int(round(row[f"{vkey}/from_timestamp"] * 30))
        rois = {}
        for f in sorted(frames):
            r = max(f - 1, 0)  # ROI geometry only; uses the proprio-verified mapping, tolerant to +-1
            b = roi(bbox_corners_world(L[f"pose/{TARGET}"][r], meta, scale), base[r], cams[f])
            if b is not None:
                rois[f] = b
                plan[g0 + f] = (ep, f)
        ctx[ep] = dict(rid=rid, q=q, rois=rois, gray={})
    c = av.open(video)
    s = c.streams.video[0]
    s.thread_type = "AUTO"
    prev = None
    for n, fr in enumerate(c.decode(s)):
        cur = cv2.cvtColor(fr.to_ndarray(format="rgb24"), cv2.COLOR_RGB2GRAY) if (n in plan or n + 1 in plan) else None
        if n in plan and prev is not None:
            ep, f = plan[n]
            if f in ctx[ep]["rois"]:
                x0, y0, x1, y1 = ctx[ep]["rois"][f]
                ctx[ep]["gray"][f] = float(np.abs(cur[y0:y1, x0:x1].astype(np.int16) - prev[y0:y1, x0:x1]).mean())
        prev = cur
    with open(out, "w") as fo:
        for ep, cx in ctx.items():
            q, rois, gray = cx["q"], cx["rois"], cx["gray"]
            fs = np.array([f for f in sorted(rois) if f in gray])
            D = np.array([gray[f] for f in fs])
            corr = {}
            for k in KS:
                M = np.abs(q[fs + k] - q[fs - 1 + k]).sum(1)
                corr[k] = float(np.corrcoef(D, M)[0, 1])
            best = max(corr, key=corr.get)
            rec = {"episode_index": int(ep), "raw_episode_id": cx["rid"], "n_frames": int(len(fs)),
                   "best_k_visual": best, "corr_by_k": corr}
            print(json.dumps({k: v for k, v in rec.items() if k != "corr_by_k"}),
                  {k: round(v, 3) for k, v in corr.items() if -3 <= k <= 2})
            fo.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:9])
