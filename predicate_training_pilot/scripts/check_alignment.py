"""Measure the index offset between published LeRobot frames and raw HDF5 state rows, per episode.

Signal: robot joint positions. Raw: robot_r1 segment = [uuid, is_asleep, root13, joint_pos[n], joint_vel[n], ...]
(EntityPrim.serialize). Published: observation.state (61-d proprio). Columns are matched without assuming the
proprio layout: each proprio dim is paired with the raw joint column that minimises RMSE at offset 0 on the
first half of the episode (calibration); offsets k in [-5, 5] are then scored on the held-out second half.
Convention reported: best k such that published frame i ~ raw state row i + k.

Usage: check_alignment.py PARQUET META_EPISODES RAW_DIR OUT_JSONL
"""
import hashlib
import json
import os
import sys

import h5py
import numpy as np
import pandas as pd


def uuid(name):
    return int(np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)))


def robot_joints(raw_path):
    h = h5py.File(raw_path, "r")
    sc = json.loads(h["data"].attrs["scene_file"])
    n = len(sc["state"]["registry"]["object_registry"]["robot_r1"]["joint_pos"])
    group = "demo_%d" % max(int(k.split("_", 1)[1]) for k in h["data"].keys() if k.startswith("demo_"))
    S = h[f"data/{group}/state"][()]
    sizes = h[f"data/{group}/state_size"][()]
    u = np.float32(uuid("robot_r1"))
    J = np.full((len(S), n), np.nan, np.float32)
    for t in range(len(S)):
        row = S[t, : sizes[t]]
        idx = np.nonzero(row == u)[0]
        idx = [i for i in idx if row[i + 1] in (0.0, 1.0) and abs(np.linalg.norm(row[i + 5:i + 9]) - 1) < 1e-3]
        assert len(idx) == 1, (raw_path, t, idx)
        J[t] = row[idx[0] + 15: idx[0] + 15 + n]
    return J, group, len(h[f"data/{group}/action"])


def main(parquet, meta, raw_dir, out):
    ep = pd.read_parquet(meta)
    df = pd.read_parquet(parquet, columns=["episode_index", "frame_index", "observation.state"])
    with open(out, "w") as fo:
        for _, e in ep.iterrows():
            d = df[df.episode_index == e.episode_index]
            raw_path = f"{raw_dir}/episode_{e.raw_episode_id:08d}.hdf5"
            if len(d) == 0 or not os.path.exists(raw_path):
                continue
            P = np.stack(d.sort_values("frame_index")["observation.state"].values).astype(np.float64)
            J, group, n_act = robot_joints(raw_path)
            T = len(P)
            half = T // 2
            moving = [c for c in range(J.shape[1]) if np.nanstd(J[:, c]) > 1e-2]
            pairs = []
            for d_ in range(P.shape[1]):
                if np.std(P[:half, d_]) < 1e-2:
                    continue
                errs = [np.sqrt(np.mean((P[:half, d_] - J[:half, c]) ** 2)) for c in moving]
                c = moving[int(np.argmin(errs))]
                if min(errs) < 0.05 * np.std(P[:half, d_]) + 1e-3:
                    pairs.append((d_, c))
            scores = {}
            for k in range(-5, 6):
                ii = np.arange(half, T)
                jj = ii + k
                ok = (jj >= 0) & (jj < len(J))
                scores[k] = float(np.mean([np.sqrt(np.mean((P[ii[ok], a] - J[jj[ok], b]) ** 2)) for a, b in pairs]))
            best = min(scores, key=scores.get)
            rec = {"episode_index": int(e.episode_index), "raw_episode_id": int(e.raw_episode_id), "demo_group": group,
                   "published_rows": T, "raw_state_rows": len(J), "raw_action_rows": n_act, "n_matched_dims": len(pairs),
                   "best_offset_k": best, "rmse_by_offset": scores,
                   "exact_match_frac_at_best": float(np.mean([np.mean(np.abs(P[half:, a] - J[half + best: T + best, b]) < 1e-5)
                                                              for a, b in pairs])) if 0 <= half + best and T + best <= len(J) else None}
            print(json.dumps({k: v for k, v in rec.items() if k != "rmse_by_offset"}), {k: round(v, 6) for k, v in scores.items() if abs(k) <= 2})
            fo.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:5])
