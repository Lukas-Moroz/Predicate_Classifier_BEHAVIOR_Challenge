"""Visual sync + projection check: draw the projected target-cabinet bbox and the OPEN label on decoded head frames."""
import json, sys
import av, cv2, numpy as np, pandas as pd
sys.path.insert(0, sys.path[0])
from build_dataset import bbox_corners_world, robot_base_poses, quat2mat, RX_PI, TARGET

raw, labels, parquet, video, from_ts, ep, meta_json, out, *frames = sys.argv[1:]
frames = [int(f) for f in frames]
base, sc = robot_base_poses(raw)
L = np.load(labels)
meta = json.load(open(meta_json))
scale = np.array(sc["objects_info"]["init_info"][TARGET]["args"]["scale"])
pq = pd.read_parquet(parquet, columns=["episode_index", "frame_index", "observation.robot2cam_pose.zed_link_camera_0"])
d = pq[pq.episode_index == int(ep)].set_index("frame_index")
g0 = int(round(float(from_ts) * 30))
want = {g0 + f: f for f in frames}
tiles = {}
c = av.open(video)
for n, fr in enumerate(c.decode(c.streams.video[0])):
    if n in want:
        f = want[n]; r = max(f - 2, 0)  # image f shows raw row f-2 (evidence/alignment_visual_*.jsonl)
        img = fr.to_ndarray(format="rgb24").copy()
        cam = np.array(d.loc[f, "observation.robot2cam_pose.zed_link_camera_0"])
        cw = bbox_corners_world(L[f"pose/{TARGET}"][r], meta, scale)
        Rb, tb = quat2mat(base[r][3:]), base[r][:3]
        pc = ((cw - tb) @ Rb - cam[:3]) @ (quat2mat(cam[3:]) @ RX_PI)
        if (pc[:, 2] > 0.05).all():
            uv = (pc[:, :2] / pc[:, 2:3] * 306 + 360).astype(int)
            for a in range(8):
                for b in range(a + 1, 8):
                    if bin(a ^ b).count("1") == 1:
                        cv2.line(img, tuple(uv[a]), tuple(uv[b]), (255, 0, 0), 2)
        txt = f"f{f} open={bool(L[f'open/{TARGET}'][r])} q={np.round(L[f'joint_pos/{TARGET}'][r], 2)}"
        cv2.putText(img, txt, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
        tiles[f] = cv2.resize(img, (360, 360))
    if n > max(want):
        break
row = np.concatenate([tiles[f] for f in frames], axis=1)
cv2.imwrite(out, cv2.cvtColor(row, cv2.COLOR_RGB2BGR))
print("wrote", out)
