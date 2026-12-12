"""Stage B: depth-based visibility/occlusion and calibration check for every candidate row (one task per call).

Generalizes predicate_training_pilot/scripts/depth_geometry_check.py (dequantization, ray grid; logic copied). The
object model is ONE oriented box = closed-state AABB from misc/metadata.json (no padding), placed with the recorded
pose at row f-2. Rays through an 8-px grid inside the clipped projected box; for rays hitting the box (entry depth
z_pred, depth_linear = optical-frame z):
  consistent: |z_meas - z_pred| < tol, tol = 0.05 m + 3% z_pred      (calibration signal; meaningful for closed objects)
  near_any:   z_meas < z_pred - tol                                   (something in front: arm, open door, wall ...)
  near_far:   z_meas < z_pred - 0.8 m                                 (something far in front: wall/other furniture;
                                                                       an open door protrudes < ~0.8 m, so this is
                                                                       label-symmetric)
Outputs per row: n_hit, frac_consistent, frac_near_any, frac_near_far, frac_beyond.
Depth is used for QC only, never as a model input. Usage: occlusion_depth.py CANDIDATES.parquet TASK OUT.parquet [EPISODE,EPISODE,...]
"""
import math
import sys

import av
import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from common import (CAMERA, K_HEAD, OFFSET_SIGN, RX_PI, STATE_OFFSET, TASKS, episodes, load_state, obj_meta, quat2mat)  # noqa

DKEY = f"videos/observation.depth_linear.{CAMERA}"
STEP = 8


def dequant(qd):  # eval/utils/obs_utils.dequantize_depth (log, 0.01-10 m, shift 3.5)
    lo, hi = math.log(0.01 + 3.5), math.log(10.0 + 3.5)
    return np.clip(np.exp(qd / 4095.0 * (hi - lo) + lo) - 3.5, 0.01, 10.0)


def main(cand_path, task, out_path, only=None):
    task = int(task)
    demos = TASKS[task][2]
    cand = pd.read_parquet(cand_path)
    cand = cand[cand.task_id == task]
    if only:
        cand = cand[cand.episode_id.isin([int(x) for x in only.split(",")])]
    eps = episodes(task, 10 if task == 8 else 8).set_index("episode_index")
    meta_eps = pd.read_parquet(demos / f"meta/episodes/chunk-{task:03d}/file-000.parquet").set_index("episode_index")
    res = []
    for ep_id, g in cand.groupby("episode_id"):
        ep = eps.loc[ep_id]
        z, meta = load_state(ep.state_path)
        base = z["base_pose"].astype(np.float64)
        dfile = demos / f"{DKEY}/chunk-{task:03d}/file-{int(meta_eps.loc[ep_id, f'{DKEY}/file_index']):03d}.mp4"
        dstart = int(round(meta_eps.loc[ep_id, f"{DKEY}/from_timestamp"] * 30))
        camtab = pd.read_parquet(ep.data_path, columns=["episode_index", "frame_index", f"observation.robot2cam_pose.{CAMERA}"])
        camtab = camtab[camtab.episode_index == ep_id].sort_values("frame_index")
        cam = np.stack(camtab[f"observation.robot2cam_pose.{CAMERA}"].values).astype(np.float64)
        box = {}
        for o in g.obj.unique():
            a = meta["init_info"][o]
            m = obj_meta(a["category"], a["model"])
            sc = np.array(a["scale"])
            box[o] = (OFFSET_SIGN * sc * np.array(m["base_link_offset"]), 0.5 * np.array(m["bbox_size"]) * sc)
        want = {f: sub for f, sub in g.groupby("frame_in_episode")}
        last = max(want)
        if not dfile.exists():
            print("missing depth", dfile, flush=True)
            continue
        with av.open(str(dfile)) as c:
            s = c.streams.video[0]
            if dstart:
                c.seek(int(max(dstart - 30, 0) / 30 / s.time_base), stream=s, backward=True)
            for fr in c.decode(s):
                gidx = int(round(fr.pts * s.time_base * 30))
                f = gidx - dstart
                if f < 0:
                    continue
                if f > last:
                    break
                if f not in want:
                    continue
                a = fr.to_ndarray()
                assert fr.format.name == "gray12le" and a.shape == (720, 720)
                r = max(f + STATE_OFFSET, 0)
                M = quat2mat(cam[f][3:]) @ RX_PI
                tc = cam[f][:3]
                Rb, tb = quat2mat(base[r][3:]), base[r][:3]
                for row in want[f].itertuples():
                    pose = z[f"pose/{row.obj}"][r].astype(np.float64)
                    Ro, to = quat2mat(pose[3:]), pose[:3]
                    x0, y0 = max(int(row.raw_x0), 0), max(int(row.raw_y0), 0)
                    x1, y1 = min(int(row.raw_x1), 719), min(int(row.raw_y1), 719)
                    us, vs = np.arange(x0 + STEP // 2, x1, STEP), np.arange(y0 + STEP // 2, y1, STEP)
                    if len(us) == 0 or len(vs) == 0:
                        res.append((row.Index, 0, np.nan, np.nan, np.nan, np.nan))
                        continue
                    UU, VV = np.meshgrid(us, vs)
                    d = np.stack([(UU - K_HEAD[0, 2]) / K_HEAD[0, 0], (VV - K_HEAD[1, 2]) / K_HEAD[1, 1],
                                  np.ones_like(UU, float)], -1).reshape(-1, 3)
                    A = M.T @ Rb.T @ Ro
                    o_l = ((tc @ Rb.T + tb) - to) @ Ro
                    d_l = d @ A
                    c0, h = box[row.obj]
                    with np.errstate(divide="ignore", invalid="ignore"):
                        t1 = (c0 - h - o_l) / d_l
                        t2 = (c0 + h - o_l) / d_l
                    tmin = np.nanmax(np.minimum(t1, t2), 1)
                    tmax = np.nanmin(np.maximum(t1, t2), 1)
                    hit = (tmax >= np.maximum(tmin, 0)) & (tmax > 0)
                    zp = np.maximum(tmin, 0)[hit]
                    if hit.sum() == 0:
                        res.append((row.Index, 0, np.nan, np.nan, np.nan, np.nan))
                        continue
                    zm = dequant(a[VV.reshape(-1)[hit], UU.reshape(-1)[hit]].astype(np.float64))
                    tol = 0.05 + 0.03 * zp
                    res.append((row.Index, int(hit.sum()), float((np.abs(zm - zp) < tol).mean()),
                                float((zm < zp - tol).mean()), float((zm < zp - 0.8).mean()), float((zm > zp + tol).mean())))
        print(task, ep_id, "done", len(res), flush=True)
    out = pd.DataFrame(res, columns=["cand_index", "n_hit", "frac_consistent", "frac_near_any", "frac_near_far", "frac_beyond"])
    out.to_parquet(out_path)


if __name__ == "__main__":
    main(*sys.argv[1:5])
