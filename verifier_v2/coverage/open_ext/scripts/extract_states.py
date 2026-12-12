"""Offline per-row simulator state for articulated objects + robot base pose from one BEHAVIOR raw HDF5. No simulator.

Generalizes predicate_training_pilot/scripts/{extract_state_labels.py, build_dataset.robot_base_poses} (logic copied):
  * Registry flat state = [n_objs, (uuid, obj_state) ...]; obj_state = [is_asleep, pos3, ori4(xyzw), linvel3, angvel3,
    joint_pos[n], joint_vel[n], non-kinematic...] (EntityPrim.serialize). uuid = float32(md5(name) % 1e8).
  * Dump filter: an object is written only when awake/changed (hdf5_data_wrapper.enable_dump_filters) -> carry the last
    serialized value forward (replay loader also skips omitted objects). Row 0 is complete (all awake at reset).
  * Group: last-numbered demo_* (as replay_obs.py).
  * Every uuid hit is checked structurally (is_asleep in {0,1}, unit quaternion, fixed furniture within 5 cm of init).
  * Robot (R1Pro, holonomic): base pose = root ∘ T(x,y,z) ∘ Rx·Ry·Rz from joint_pos[0:6] (pilot assumption, validated by
    projection overlays there and in this dataset's contact sheets).

Objects extracted: every registry object with joints whose category is in CATS (doors/dishwasher/oven excluded).
Usage: extract_states.py RAW.hdf5 OUT.npz
"""
import hashlib
import json
import sys

import h5py
import numpy as np

CATS = {"fridge", "top_cabinet", "bottom_cabinet", "bottom_cabinet_no_top", "microwave",
        "washer", "oven", "dishwasher", "toolbox", "laptop", "door", "car", "sliding_door", "recycling_bin"}  # coverage/open_ext: extended


def uuid(name):
    return int(np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)))


def quat2mat(q):  # xyzw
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


def main(raw_path, out_path):
    h = h5py.File(raw_path, "r")
    sc = json.loads(h["data"].attrs["scene_file"])
    reg = sc["state"]["registry"]["object_registry"]
    ii = sc["objects_info"]["init_info"]
    inst_to_name = sc["metadata"]["task"]["inst_to_name"]
    robot = inst_to_name["agent.n.01_1"]
    assert robot in reg and (ii[robot]["class_name"] == "R1Pro" or ii[robot]["args"].get("model") == "r1pro"), robot
    objs = [n for n, r in reg.items() if r.get("joint_pos") and ii.get(n, {}).get("args", {}).get("category") in CATS]
    u2n = {}
    for n in reg:
        u2n.setdefault(uuid(n), []).append(n)
    assert all(len(v) == 1 for v in u2n.values()), "uuid collision in registry"
    nj = {n: len(reg[n]["joint_pos"]) for n in objs}
    init_pos = {n: np.array(reg[n]["root_link"]["pos"]) for n in objs}
    group = "demo_%d" % max(int(k.split("_", 1)[1]) for k in h["data"].keys() if k.startswith("demo_"))
    S = h[f"data/{group}/state"]
    sizes = h[f"data/{group}/state_size"][()]
    T = len(S)
    jp = {n: np.full((T, nj[n]), np.nan, np.float32) for n in objs}
    pose = {n: np.full((T, 7), np.nan, np.float32) for n in objs}
    present = {n: np.zeros(T, bool) for n in objs}
    base = np.full((T, 7), np.nan)
    ur = np.float32(uuid(robot))
    bad = 0
    for s in range(0, T, 512):
        block = S[s:s + 512]
        for k, row in enumerate(block):
            t = s + k
            row = row[: sizes[t]]
            # robot
            idx = [i for i in np.nonzero(row == ur)[0] if i + 21 <= len(row) and row[i + 1] in (0.0, 1.0)
                   and abs(np.linalg.norm(row[i + 5:i + 9]) - 1) < 1e-3]
            assert len(idx) == 1, f"robot hits {len(idx)} at row {t}"
            i = idx[0]
            root_p, root_R = row[i + 2:i + 5].astype(np.float64), quat2mat(row[i + 5:i + 9].astype(np.float64))
            x, y, z, rx, ry, rz = row[i + 15:i + 21].astype(np.float64)
            base[t, :3] = root_p + root_R @ np.array([x, y, z])
            base[t, 3:] = mat2quat(root_R @ euler_chain(rx, ry, rz))
            for n in objs:
                u = np.float32(uuid(n))
                ok = []
                hits = np.nonzero(row == u)[0]
                for i in hits:
                    if i + 15 + nj[n] > len(row):
                        continue
                    asleep, p, q = row[i + 1], row[i + 2:i + 5], row[i + 5:i + 9]
                    if asleep not in (0.0, 1.0) or abs(np.linalg.norm(q) - 1) > 1e-3:
                        continue
                    if np.linalg.norm(p - init_pos[n]) > 0.05:
                        continue
                    ok.append(i)
                bad += len(hits) - len(ok)
                assert len(ok) <= 1, f"ambiguous uuid hits for {n} at row {t}"
                if ok:
                    i = ok[0]
                    present[n][t] = True
                    pose[n][t] = row[i + 2:i + 9]
                    jp[n][t] = row[i + 15:i + 15 + nj[n]]
    out = {"T": T, "bad_uuid_hits": bad, "base_pose": base.astype(np.float32)}
    never = []
    for n in objs:
        if not present[n].any():
            never.append(n)  # kinematic-only / never awake: static at scene init
            jp[n][:] = np.array(reg[n]["joint_pos"], np.float32)
            p = reg[n]["root_link"]
            pose[n][:] = np.r_[p["pos"], p["ori"]]
            present[n][0] = True
        assert present[n][0], f"row 0 must contain {n}"
        idx = np.where(present[n], np.arange(T), 0)
        np.maximum.accumulate(idx, out=idx)
        out[f"present/{n}"] = present[n]
        out[f"last_row/{n}"] = idx
        out[f"pose/{n}"] = pose[n][idx]
        out[f"joint_pos/{n}"] = jp[n][idx]
    meta = {"raw": raw_path, "demo_group": group, "objects": objs, "never_serialized": never, "robot": robot,
            "inst_to_name": inst_to_name, "versions": sc["versions"], "n_state_rows": T,
            "init_info": {n: ii[n]["args"] for n in objs}}
    out["meta"] = json.dumps(meta)
    np.savez_compressed(out_path, **out)
    print(json.dumps({"raw": raw_path, "T": T, "bad_uuid_hits": bad, "never": never,
                      "present_frac": {n: round(float(present[n].mean()), 3) for n in objs},
                      "jmax": {n: [round(float(v), 3) for v in np.nanmax(jp[n], 0)] for n in objs}}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
