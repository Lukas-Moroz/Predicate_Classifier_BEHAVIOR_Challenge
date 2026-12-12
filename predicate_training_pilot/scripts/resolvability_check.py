"""Is the OPEN threshold resolvable at 128x128, and are both cabinets in frame together? Geometry only (validated
projection: build_dataset / depth_geometry_check). Read-only; writes OUT_DIR/resolvability.{parquet,json}.

Per sampled frame (image f <-> raw row f-2), for each cabinet (target _1 and same-model distractor _0):
  * projected silhouette bbox (clipped to image) width/height in 128-px units, and whether the centre is in frame
  * for the target: pixel displacement (128-px units) of each door's free-edge corners between q = 0 and
    q = threshold (0.096 rad, 5.5 deg) -> how many pixels the decision boundary moves at the classifier input
Frustum geometry only: occlusion is NOT modelled here (see depth_geometry_check for measured occlusion).

Usage: resolvability_check.py DATASET_DIR PARQUET RAW_DIR OBJ_META JOINT_FRAMES OUT_DIR
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from build_dataset import RX_PI, quat2mat, robot_base_poses  # noqa: E402
from depth_geometry_check import Cabinet, rz  # noqa: E402

S = 128 / 720
THR = 0.05 * 1.9198616  # rad


def project(Pw, base, cam):
    pc = ((Pw - base[:3]) @ quat2mat(base[3:]) - cam[:3]) @ (quat2mat(cam[3:]) @ RX_PI)
    ok = pc[:, 2] > 0.05
    uv = np.full((len(Pw), 2), np.nan)
    uv[ok] = pc[ok, :2] / pc[ok, 2:3] * 306 + 360
    return uv, ok


def corners(c, h):
    sg = np.array([[a, b, d] for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)])
    return c + sg * h


def main(ds, parquet, raw_dir, obj_meta, jframes, out):
    cab = Cabinet(json.load(open(obj_meta)), json.load(open(jframes)))
    idx = pd.read_parquet(f"{ds}/index_qc.parquet")
    pq = pd.read_parquet(parquet, columns=["episode_index", "frame_index", "observation.robot2cam_pose.zed_link_camera_0"])
    rows = []
    for ep, d in idx.groupby("episode_index"):
        rid = int(d.raw_episode_id.iloc[0])
        L = np.load(f"{ds}/labels_{rid:08d}.npz")
        base, _ = robot_base_poses(f"{raw_dir}/episode_{rid:08d}.hdf5")
        cams = np.stack(pq[pq.episode_index == ep].sort_values("frame_index")["observation.robot2cam_pose.zed_link_camera_0"].values)
        T = len(base)
        for f in d.frame_index.values:
            r = max(f - 2, 0)
            cam = cams[min(max(f - 1, 0), len(cams) - 1)]
            rec = {"episode_index": ep, "frame_index": int(f)}
            for tag, name in (("t", "top_cabinet_tynnnw_1"), ("d", "top_cabinet_tynnnw_0")):
                pose = L[f"pose/{name}"][r].astype(np.float64)
                Rw, tw = quat2mat(pose[3:]), pose[:3]
                Pw = tw + corners(cab.base_c, cab.base_h) @ Rw.T
                uv, ok = project(Pw, base[r], cam)
                ctr, okc = project(tw[None] + (Rw @ cab.base_c)[None], base[r], cam)
                in_frame = bool(okc[0] and (0 <= ctr[0]).all() and (ctr[0] < 720).all())
                if ok.all():
                    x0, y0 = np.clip(np.nanmin(uv, 0), 0, 720)
                    x1, y1 = np.clip(np.nanmax(uv, 0), 0, 720)
                    rec[f"{tag}_w128"], rec[f"{tag}_h128"] = (x1 - x0) * S, (y1 - y0) * S
                else:
                    rec[f"{tag}_w128"] = rec[f"{tag}_h128"] = 0.0
                rec[f"{tag}_center_in_frame"] = in_frame
                if tag == "t":
                    disp = []
                    for (p0, R0, R1, c, h) in cab.doors:
                        cs = corners(c, h)
                        free = cs[np.argsort(-np.abs(cs[:, 1]))[:4]] if abs(c[1]) > 0 else cs  # farthest from hinge
                        far = cs[np.argsort(-np.linalg.norm(cs[:, :2], axis=1))[:4]]
                        pts = []
                        for qq in (0.0, THR):
                            Rbd = R0 @ rz(qq) @ R1.T
                            pts.append(tw + (p0 + far @ Rbd.T) @ Rw.T)
                        u0, ok0 = project(pts[0], base[r], cam)
                        u1, ok1 = project(pts[1], base[r], cam)
                        inimg = lambda u: (u >= 0).all(1) & (u < 720).all(1)  # noqa: E731
                        m = ok0 & ok1 & inimg(np.nan_to_num(u0, nan=-1)) & inimg(np.nan_to_num(u1, nan=-1))
                        disp.append(float(np.nanmax(np.linalg.norm(u1[m] - u0[m], axis=1)) * S) if m.any() else np.nan)
                    rec["t_door_edge_disp128_at_threshold_max"] = np.nanmax(disp) if not np.all(np.isnan(disp)) else np.nan
            rows.append(rec)
    df = pd.DataFrame(rows).merge(idx[["episode_index", "frame_index", "open_target", "split", "skill", "flag_any"]],
                                  on=["episode_index", "frame_index"])
    os.makedirs(out, exist_ok=True)
    df.to_parquet(f"{out}/resolvability.parquet")
    t_in = df[df.t_center_in_frame]
    both = df[df.t_center_in_frame & df.d_center_in_frame]
    mid = df.open_target & ~df.skill.str.contains("open door|close door")
    summ = {
        "frames": int(len(df)),
        "target_center_in_frame": int(len(t_in)),
        "target_bbox_w128_median_when_in_frame": round(float(t_in.t_w128.median()), 1),
        "target_bbox_h128_median_when_in_frame": round(float(t_in.t_h128.median()), 1),
        "door_edge_disp128_at_threshold": {q: round(float(t_in.t_door_edge_disp128_at_threshold_max.quantile(q)), 2)
                                           for q in (0.1, 0.5, 0.9)},
        "frac_in_frame_with_threshold_disp_lt_1px": round(float((t_in.t_door_edge_disp128_at_threshold_max < 1).mean()), 3),
        "frac_in_frame_with_threshold_disp_lt_2px": round(float((t_in.t_door_edge_disp128_at_threshold_max < 2).mean()), 3),
        "distractor_center_in_frame": int(df.d_center_in_frame.sum()),
        "both_cabinets_center_in_frame": int(len(both)),
        "mid_task_target_open_frames_with_distractor_in_frame": int((mid & df.d_center_in_frame).sum()),
        "by_split_distractor_in_frame": df[df.d_center_in_frame].split.value_counts().to_dict(),
    }
    json.dump(summ, open(f"{out}/resolvability.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:7])
