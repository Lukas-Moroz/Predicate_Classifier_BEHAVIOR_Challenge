"""Per-task validation of the published-RGB-frame <-> raw-state-row offset (generalizes the pilot's
check_visual_offset.py [door ROI] and check_visual_offset_base.py [base ego-motion]; logic copied).

Hypothesis H_k: published frame f shows raw row f+k. For each checked episode:
  * base:  corr over all frames of D(f)=mean|I_f-I_{f-1}| (whole image, gray, 180^2) with base motion between rows
           f-1+k and f+k (|dyaw|+|dxy|).
  * door:  corr, over frames within 90 frames of target joint motion, of the ROI-restricted D(f) (projected target bbox
           at row f-2) with sum|dq| between rows f-1+k and f+k.
Usage: check_offset.py TASK N_EPISODES OUT_JSONL TARGET [TARGET ...]
"""
import json
import sys

import av
import cv2
import numpy as np

sys.path.insert(0, sys.path[0])
from common import CATEGORY, bbox_local_corners, episodes, load_state, obj_meta, project_box, quat2mat, to_camera  # noqa
import pandas as pd  # noqa: E402

KS = list(range(-5, 6))


def main(task, n, out, *targets):
    task, n = int(task), int(n)
    eps = episodes(task, 8)
    eps = eps[eps.video_start == 0].head(n) if (eps.video_start == 0).any() else eps.head(n)
    recs = []
    for _, ep in eps.iterrows():
        z, meta = load_state(ep.state_path)
        L = int(ep.length)
        base = z["base_pose"].astype(np.float64)
        cam = pd.read_parquet(ep.data_path, columns=["episode_index", "frame_index", "observation.robot2cam_pose.zed_link_camera_0"])
        cam = cam[cam.episode_index == ep.episode_index].sort_values("frame_index")
        cam = np.stack(cam["observation.robot2cam_pose.zed_link_camera_0"].values).astype(np.float64)
        assert len(cam) == L
        tg = [t for t in targets if f"joint_pos/{t}" in z.files]
        q = {t: z[f"joint_pos/{t}"].astype(np.float64) for t in tg}
        corners = {}
        for t in tg:
            a = meta["init_info"][t]
            corners[t] = bbox_local_corners(obj_meta(a["category"], a["model"]), np.array(a["scale"]))
        D = np.full(L, np.nan)
        Droi = {t: np.full(L, np.nan) for t in tg}
        with av.open(ep.video_path) as c:
            s = c.streams.video[0]
            s.thread_type = "AUTO"
            start = int(ep.video_start)
            if start:
                c.seek(int((start - 30) / 30 / s.time_base), stream=s, backward=True)
            prev = None
            for fr in c.decode(s):
                g = int(round(fr.pts * s.time_base * 30))
                if g < start:
                    continue
                f = g - start
                if f >= L:
                    break
                img = cv2.cvtColor(fr.to_ndarray(format="rgb24"), cv2.COLOR_RGB2GRAY).astype(np.int16)
                if prev is not None:
                    D[f] = np.abs(cv2.resize(img, (180, 180), interpolation=cv2.INTER_AREA)
                                  - cv2.resize(prev, (180, 180), interpolation=cv2.INTER_AREA)).mean()
                    r = max(f - 2, 0)
                    for t in tg:
                        raw = project_box(to_camera(corners[t], z[f"pose/{t}"][r].astype(np.float64), base[r], cam[f]))
                        if raw is None:
                            continue
                        x0, y0 = np.clip(raw[:2], 0, 720).astype(int)
                        x1, y1 = np.clip(raw[2:], 0, 720).astype(int)
                        if x1 - x0 >= 20 and y1 - y0 >= 20:
                            Droi[t][f] = np.abs(img[y0:y1, x0:x1] - prev[y0:y1, x0:x1]).mean()
                prev = img
        yaw = np.array([np.arctan2(R[1, 0], R[0, 0]) for R in (quat2mat(qq) for qq in base[:, 3:])])
        mot = np.abs(np.angle(np.exp(1j * np.diff(yaw)))) + np.linalg.norm(np.diff(base[:, :2], axis=0), axis=1)
        fs = np.arange(6, min(L, len(mot) - 6))
        fs = fs[np.isfinite(D[fs])]
        corr_b = {k: float(np.corrcoef(D[fs], mot[fs - 1 + k])[0, 1]) for k in KS}
        rec = {"task": task, "episode_index": int(ep.episode_index), "raw_episode_id": int(ep.raw_episode_id),
               "best_k_base": max(corr_b, key=corr_b.get), "corr_base": corr_b, "door": {}}
        for t in tg:
            dq = np.abs(np.diff(q[t], axis=0)).sum(1)
            mov = np.nonzero(dq > 5e-3)[0]
            sel = set()
            for m in mov:
                sel.update(range(max(m - 90, 6), min(m + 90, L - 6, len(dq) - 6)))
            sel = np.array(sorted(f for f in sel if np.isfinite(Droi[t][f])))
            if len(sel) < 50:
                rec["door"][t] = {"n": int(len(sel))}
                continue
            cd = {k: float(np.corrcoef(Droi[t][sel], dq[sel - 1 + k])[0, 1]) for k in KS}
            rec["door"][t] = {"n": int(len(sel)), "best_k": max(cd, key=cd.get), "corr": cd}
        print(json.dumps({"task": task, "ep": rec["episode_index"], "base_best": rec["best_k_base"],
                          "base": {k: round(v, 3) for k, v in corr_b.items() if -4 <= k <= 0},
                          "door": {t: (d.get("best_k"), {k: round(v, 3) for k, v in d.get("corr", {}).items() if -4 <= k <= 0})
                                   for t, d in rec["door"].items()}}), flush=True)
        recs.append(rec)
    with open(out, "w") as fo:
        for r in recs:
            fo.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
