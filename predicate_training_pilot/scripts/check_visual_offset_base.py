"""Second independent visual offset check: whole-image change vs robot BASE motion (camera ego-motion).

D(f) = mean |I_f - I_{f-1}| over the whole head image (grayscale, 4x downsampled); M_k(f) = |d yaw| + |d xy| of the
robot base between raw rows f-1+k and f+k (base pose from the six virtual base joints). Peak k => image f shows
row f+k. Base motion moves every pixel, so the arm/door confound of check_visual_offset.py is diluted.

Usage: check_visual_offset_base.py PILOT_CSV META_EPISODES VIDEO RAW_DIR OUT_JSONL
"""
import json
import sys

import av
import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from build_dataset import quat2mat, robot_base_poses  # noqa: E402

KS = list(range(-5, 6))


def main(pilot_csv, meta_eps, video, raw_dir, out):
    pilot = pd.read_csv(pilot_csv)
    eps = pd.read_parquet(meta_eps).set_index("episode_index").loc[pilot.episode_index]
    vkey = "videos/observation.rgb.zed_link_camera_0"
    owner = {}
    for ep, row in eps.iterrows():
        g0 = int(round(row[f"{vkey}/from_timestamp"] * 30))
        for f in range(int(row.length)):
            owner[g0 + f] = (ep, f)
    D = {ep: np.full(int(row.length), np.nan) for ep, row in eps.iterrows()}
    c = av.open(video)
    s = c.streams.video[0]
    s.thread_type = "AUTO"
    prev = None
    for n, fr in enumerate(c.decode(s)):
        cur = cv2.resize(cv2.cvtColor(fr.to_ndarray(format="rgb24"), cv2.COLOR_RGB2GRAY), (180, 180),
                         interpolation=cv2.INTER_AREA).astype(np.int16)
        ep, f = owner[n]
        if f > 0:
            D[ep][f] = np.abs(cur - prev).mean()
        prev = cur
    with open(out, "w") as fo:
        for ep, row in eps.iterrows():
            rid = int(row.raw_episode_id)
            base, _ = robot_base_poses(f"{raw_dir}/episode_{rid:08d}.hdf5")
            yaw = np.array([np.arctan2(R[1, 0], R[0, 0]) for R in (quat2mat(q) for q in base[:, 3:])])
            dyaw = np.abs(np.angle(np.exp(1j * np.diff(yaw))))
            dxy = np.linalg.norm(np.diff(base[:, :2], axis=0), axis=1)
            mot = dyaw + dxy  # motion between rows j and j+1, stored at j
            fs = np.arange(6, int(row.length) - 6)
            corr = {k: float(np.corrcoef(D[ep][fs], mot[fs - 1 + k])[0, 1]) for k in KS}
            best = max(corr, key=corr.get)
            rec = {"episode_index": int(ep), "raw_episode_id": rid, "best_k_base_visual": best, "corr_by_k": corr}
            print(json.dumps({"ep": int(ep), "best": best}), {k: round(v, 3) for k, v in corr.items() if -4 <= k <= 1})
            fo.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:6])
