"""Depth-based check of camera calibration, cabinet visibility (incl. occlusion) and frame sync, using the
published head DEPTH video and the recorded cabinet state. No simulator. Writes only to OUT_DIR.

Model of the cabinet: three oriented boxes from asset metadata (visual link bboxes of base_link, leftdoor,
rightdoor). Doors are placed at the recorded joint angle via the USD hinge frames
(T_base_door(q) = T(p0) R0 Rz(q) R1^-1, evidence/validation_v2/usd_joint_frames_tynnnw.json).
Rays are cast through a 90x90 pixel grid (every 8th pixel) with K = [[306,0,360],[0,306,360]]; camera->base as in
eval/utils/obs_utils.depth_to_pcd; base pose from the six virtual base joints (build_dataset.robot_base_poses).

Per pixel hitting the predicted cabinet (depth_linear = z in the OpenCV camera frame):
  consistent  |meas - pred| <  tol   (tol = 0.03 m + 2% of pred)
  occluded    meas < pred - tol      (something nearer, e.g. the arm)
  beyond      meas > pred + tol      (model surface absent at that pixel)
Hypothesis H(k_cam, k_door): image f shows camera/base pose of raw row f+k_cam (robot2cam from parquet frame
f+k_cam+1, since proprio at frame j = row j-1) and cabinet joint state of row f+k_door. Score = number of
consistent pixels.

Usage: depth_geometry_check.py PILOT_CSV META_EPISODES PARQUET DEPTH_CHUNK_DIR RAW_DIR DATASET_DIR OBJ_META_JSON
       JOINT_FRAMES_JSON OUT_DIR
"""
import json
import math
import os
import sys

import av
import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from build_dataset import RX_PI, TARGET, quat2mat, robot_base_poses  # noqa: E402

FX, CX, W = 306.0, 360.0, 720
GRID = np.arange(4, 720, 8)
UU, VV = np.meshgrid(GRID, GRID)
DIRS = np.stack([(UU - CX) / FX, (VV - CX) / FX, np.ones_like(UU, dtype=float)], -1).reshape(-1, 3)  # z = 1
KS = list(range(-4, 3))
MOTION_DQ = 0.003  # rad per row: door considered moving


def dequant(qd):  # eval/utils/obs_utils.dequantize_depth with the dataset's info (log, 0.01-10 m, shift 3.5)
    lo, hi = math.log(0.01 + 3.5), math.log(10.0 + 3.5)
    return np.clip(np.exp(qd / 4095.0 * (hi - lo) + lo) - 3.5, 0.01, 10.0)


def quat_wxyz_mat(q):
    w, x, y, z = q
    return quat2mat(np.array([x, y, z, w]))


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def box_from(meta_bb):
    t = np.array(meta_bb["visual"]["axis_aligned"]["transform"])
    return t[:3, 3], np.array(meta_bb["visual"]["axis_aligned"]["extent"]) / 2


def ray_box(origin, dirs, R, c, half):
    """Entry parameter t (rays o + t d) for an oriented box (world rotation R, centre c, half extents)."""
    o = (origin - c) @ R
    d = dirs @ R
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = (-half - o) / d
        t2 = (half - o) / d
    tmin = np.nanmax(np.minimum(t1, t2), 1)
    tmax = np.nanmin(np.maximum(t1, t2), 1)
    hit = (tmax >= np.maximum(tmin, 0)) & (tmax > 0)
    return np.where(hit, np.maximum(tmin, 0), np.inf)


class Cabinet:
    def __init__(self, obj_meta, frames):
        lb = obj_meta["link_bounding_boxes"]
        self.base_c, self.base_h = box_from(lb["base_link"])
        self.doors = []
        for j in frames["joints"]:
            link = j["body1"].split("/")[-1]
            c, h = box_from(lb[link])
            R0, R1 = quat_wxyz_mat(j["localRot0_wxyz"]), quat_wxyz_mat(j["localRot1_wxyz"])
            assert np.allclose(j["localPos1"], 0)
            self.doors.append((np.array(j["localPos0"]), R0, R1, c, h))  # joint order = left, right = state order

    def depth(self, cab_pose, q, cam_origin_w, dirs_w, R_wc):
        Rw, tw = quat2mat(cab_pose[3:]), cab_pose[:3]
        boxes = [(Rw, tw + Rw @ self.base_c, self.base_h)]
        for (p0, R0, R1, c, h), qi in zip(self.doors, q):
            Rbd = R0 @ rz(qi) @ R1.T
            boxes.append((Rw @ Rbd, tw + Rw @ (p0 + Rbd @ c), h))
        t = np.min([ray_box(cam_origin_w, dirs_w, R, c, hh) for R, c, hh in boxes], 0)
        return t  # with camera-frame dirs having z=1, t is depth_linear


def camera(base_row, cam_rel):
    Rb, tb = quat2mat(base_row[3:]), base_row[:3]
    Mc = quat2mat(cam_rel[3:]) @ RX_PI
    R_wc = Rb @ Mc
    origin = tb + Rb @ cam_rel[:3]
    return origin, DIRS @ R_wc.T, R_wc


def classify(meas, pred):
    hit = np.isfinite(pred) & (pred < 10)
    tol = 0.03 + 0.02 * np.where(hit, pred, 0)
    cons = hit & (np.abs(meas - pred) < tol)
    occ = hit & (meas < pred - tol)
    bey = hit & (meas > pred + tol)
    return hit, cons, occ, bey


def main(pilot_csv, meta_eps, parquet, depth_dir, raw_dir, ds, obj_meta, jframes, out):
    os.makedirs(out, exist_ok=True)
    cab = Cabinet(json.load(open(obj_meta)), json.load(open(jframes)))
    pilot = pd.read_csv(pilot_csv)
    eps = pd.read_parquet(meta_eps).set_index("episode_index").loc[pilot.episode_index]
    vkey = "videos/observation.depth_linear.zed_link_camera_0"
    pq = pd.read_parquet(parquet, columns=["episode_index", "frame_index", "observation.robot2cam_pose.zed_link_camera_0"])
    idx = pd.read_parquet(f"{ds}/index_qc.parquet")
    need, ctx = {}, {}
    for ep, row in eps.iterrows():
        rid = int(row.raw_episode_id)
        L = np.load(f"{ds}/labels_{rid:08d}.npz")
        q = L[f"joint_pos/{TARGET}"].astype(np.float64)
        dq = np.abs(np.diff(q, axis=0)).max(1)
        moving_rows = np.nonzero(dq > MOTION_DQ)[0]
        n = int(row.length)
        motion_frames = sorted({f for r in moving_rows for f in (r + 1, r + 2, r + 3) if 6 <= f < n - 6})
        sampled = idx[idx.episode_index == ep].frame_index.values
        base, _ = robot_base_poses(f"{raw_dir}/episode_{rid:08d}.hdf5")
        cams = np.stack(pq[pq.episode_index == ep].sort_values("frame_index")["observation.robot2cam_pose.zed_link_camera_0"].values)
        g0 = int(round(row[f"{vkey}/from_timestamp"] * 30))
        fidx = int(row[f"{vkey}/file_index"])
        for f in set(sampled) | set(motion_frames):
            need.setdefault(fidx, {})[g0 + f] = (ep, int(f))
        ctx[ep] = dict(rid=rid, q=q, pose=L[f"pose/{TARGET}"].astype(np.float64), base=base, cams=cams,
                       sampled=sampled, motion=np.array(motion_frames), depth={}, n=n)
    for fidx, want in sorted(need.items()):
        c = av.open(f"{depth_dir}/file-{fidx:03d}.mp4")
        s = c.streams.video[0]
        s.thread_type = "AUTO"
        for n_, fr in enumerate(c.decode(s)):
            if n_ in want:
                a = fr.to_ndarray()
                assert fr.format.name == "gray12le" and a.shape == (720, 720) and a.max() < 4096
                ep, f = want[n_]
                ctx[ep]["depth"][f] = dequant(a[GRID][:, GRID].astype(np.float64).reshape(-1))
    for ep, cx in ctx.items():
        missing = (set(cx["sampled"]) | set(cx["motion"].tolist())) - set(cx["depth"])
        assert not missing, (ep, len(missing))

    vis_rows, sync_rows = [], []
    for ep, cx in ctx.items():
        T, n = len(cx["q"]), cx["n"]

        def pred(f, k_cam, k_door):
            rc = int(np.clip(f + k_cam, 0, T - 1))
            jc = int(np.clip(f + k_cam + 1, 0, n - 1))
            rd = int(np.clip(f + k_door, 0, T - 1))
            o, dw, R = camera(cx["base"][rc], cx["cams"][jc])
            return cab.depth(cx["pose"][rd], cx["q"][rd], o, dw, R)

        # 1) visibility + calibration on every sampled (10 Hz) frame, mapping k = -2
        for f in cx["sampled"]:
            meas = cx["depth"][f]
            hit, cons, occ, bey = classify(meas, pred(f, -2, -2))
            closed = not (cx["q"][max(f - 2, 0)] > 0.0960).any()
            vis_rows.append({"episode_index": ep, "frame_index": int(f), "hit_px": int(hit.sum()),
                             "consistent_px": int(cons.sum()), "occluded_px": int(occ.sum()), "beyond_px": int(bey.sum()),
                             "cabinet_closed": closed,
                             "median_abs_err_consistent_or_beyond": float(np.median(np.abs(meas - pred(f, -2, -2))[cons | bey]))
                             if (cons | bey).any() else None})
        # 2) sync scan on door-motion frames (30 Hz)
        for f in cx["motion"]:
            meas = cx["depth"][f]
            rec = {"episode_index": ep, "frame_index": int(f)}
            for k in KS:
                rec[f"joint_k{k}"] = int(classify(meas, pred(f, k, k))[1].sum())
                rec[f"door_only_camk-1_k{k}"] = int(classify(meas, pred(f, -1, k))[1].sum())
                rec[f"door_only_camk-2_k{k}"] = int(classify(meas, pred(f, -2, k))[1].sum())
            sync_rows.append(rec)
        print("episode", ep, "sampled", len(cx["sampled"]), "motion frames", len(cx["motion"]), flush=True)

    vis = pd.DataFrame(vis_rows)
    vis.to_parquet(f"{out}/depth_visibility_per_frame.parquet")
    sync = pd.DataFrame(sync_rows)
    sync.to_parquet(f"{out}/depth_sync_per_frame.parquet")

    # summaries
    v = vis[vis.hit_px >= 50]
    calib = v[v.cabinet_closed & (v.occluded_px < 0.1 * v.hit_px)]
    summ = {
        "frames_sampled": int(len(vis)),
        "frames_with_cabinet_in_frustum_ge50px": int(len(v)),
        "frames_with_any_cabinet_px": int((vis.hit_px > 0).sum()),
        "calibration_closed_unoccluded_frames": int(len(calib)),
        "calibration_consistent_fraction_median": float((calib.consistent_px / calib.hit_px).median()),
        "calibration_consistent_fraction_p10": float((calib.consistent_px / calib.hit_px).quantile(0.1)),
        "calibration_median_abs_depth_err_m": float(calib.median_abs_err_consistent_or_beyond.median()),
        "visible_fraction_median_in_frustum": float((v.consistent_px / v.hit_px).median()),
        "occluded_fraction_median_in_frustum": float((v.occluded_px / v.hit_px).median()),
        "frames_in_frustum_but_ge50pct_occluded": int((v.occluded_px >= 0.5 * v.hit_px).sum()),
    }
    per_ep = []
    for ep, g in sync.groupby("episode_index"):
        r = {"episode_index": int(ep), "motion_frames": int(len(g))}
        for fam in ("joint", "door_only_camk-1", "door_only_camk-2"):
            tot = {k: int(g[f"{fam}_k{k}"].sum()) for k in KS}
            r[f"{fam}_best_k"] = max(tot, key=tot.get)
            r[f"{fam}_consistent_px_by_k"] = tot
        per_ep.append(r)
    summ["sync_per_episode"] = per_ep
    for fam in ("joint", "door_only_camk-1", "door_only_camk-2"):
        tot = {k: int(sync[f"{fam}_k{k}"].sum()) for k in KS}
        summ[f"sync_all_{fam}_consistent_px_by_k"] = tot
        # frame-level votes: share of motion frames whose best k is each value (ties -> skipped)
        arr = sync[[f"{fam}_k{k}" for k in KS]].values
        best = arr.argmax(1)
        unique = (arr == arr.max(1, keepdims=True)).sum(1) == 1
        summ[f"sync_all_{fam}_frame_votes"] = {KS[i]: int(((best == i) & unique).sum()) for i in range(len(KS))}
    json.dump(summ, open(f"{out}/depth_geometry_summary.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != "sync_per_episode"}, indent=1))
    for r in per_ep:
        print(r["episode_index"], r["motion_frames"], "best k joint/doorOnly(cam-1)/doorOnly(cam-2):",
              r["joint_best_k"], r["door_only_camk-1_best_k"], r["door_only_camk-2_best_k"])


if __name__ == "__main__":
    main(*sys.argv[1:10])
