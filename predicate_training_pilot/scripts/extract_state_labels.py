"""Offline extraction of per-step simulator state for selected objects from a BEHAVIOR raw HDF5 recording,
and evaluation of the OmniGibson `Open` predicate rule on that state. No simulator launch.

Source facts this relies on (OmniGibson repo checkout, see evidence/source_facts.md):
  * Registry flat state = [n_objs, (uuid, obj_state) ...]; objects are dumped only when `obj.is_active and
    obj.initialized` (envs/hdf5_data_wrapper.py enable_dump_filters), is_active == awake or state updated
    (objects/usd_object.py). All objects are awake at reset -> row 0 is complete.
  * An omitted object was asleep (static) at that step; the replay loader skips omitted objects
    (utils/registry_utils.py _load_state), so the last serialized value is what replay would also hold.
  * EntityPrim.serialize = [is_asleep, root_link(pos3, ori4, lin_vel3, ang_vel3), joint_pos[n], joint_vel[n]],
    followed by non-kinematic object states.
  * Open (object_states/open_state.py): joint is open if pos past (1-f)*closed_end + f*open_end with f=0.05;
    no `openable_joint_ids` metadata -> all joints, direction +1 (closed_end = lower limit); object open if ANY
    relevant joint open.

Usage: extract_state_labels.py RAW.hdf5 JOINT_LIMITS.json OUT.npz
"""
import hashlib
import json
import sys

import h5py
import numpy as np

F_OPEN = 0.05  # m.JOINT_THRESHOLD_BY_TYPE[REVOLUTE/PRISMATIC]


def uuid(name):
    return int(np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)))


def main(raw_path, limits_path, out_path):
    limits = json.load(open(limits_path))  # {model: {"joints": [{"lower_rad", "upper_rad"}...]}}
    h = h5py.File(raw_path, "r")
    sc = json.loads(h["data"].attrs["scene_file"])
    reg = sc["state"]["registry"]["object_registry"]
    inst_to_name = sc["metadata"]["task"]["inst_to_name"]
    names = list(reg.keys())
    u2n = {}
    for n in names:
        u2n.setdefault(uuid(n), []).append(n)
    assert all(len(v) == 1 for v in u2n.values()), "uuid collision in registry"

    # Openable targets: task-scope objects that have joints and whose model limits we have.
    tracked = [n for n in inst_to_name.values() if n in reg]
    openables = [n for n in tracked if reg[n].get("joint_pos") and n.split("_")[-2] in limits]
    movables = [n for n in tracked if reg[n].get("joint_pos") is None and n != "robot_r1" and "floor" not in n]
    nj = {n: len(reg[n]["joint_pos"]) for n in openables}
    init_pos = {n: np.array(reg[n]["root_link"]["pos"]) for n in tracked}

    # Same group choice as OmniGibson/scripts/learning/replay_obs.py: last-numbered demo_* group.
    group = "demo_%d" % max(int(k.split("_", 1)[1]) for k in h["data"].keys() if k.startswith("demo_"))
    S = h[f"data/{group}/state"]
    sizes = h[f"data/{group}/state_size"][()]
    T = len(S)
    jp = {n: np.full((T, nj[n]), np.nan, np.float32) for n in openables}
    pose = {n: np.full((T, 7), np.nan, np.float32) for n in openables + movables}
    present = {n: np.zeros(T, bool) for n in openables + movables}
    bad_hits = 0
    for s in range(0, T, 512):
        block = S[s:s + 512]
        for k, row in enumerate(block):
            t = s + k
            row = row[: sizes[t]]
            for n in openables + movables:
                idx = np.nonzero(row == np.float32(uuid(n)))[0]
                ok = []
                for i in idx:
                    if i + 15 > len(row):
                        continue
                    asleep, p, q = row[i + 1], row[i + 2:i + 5], row[i + 5:i + 9]
                    if asleep not in (0.0, 1.0) or abs(np.linalg.norm(q) - 1) > 1e-3:
                        continue
                    if n in openables and np.linalg.norm(p - init_pos[n]) > 0.05:  # fixed furniture
                        continue
                    ok.append(i)
                bad_hits += len(idx) - len(ok)
                assert len(ok) <= 1, f"ambiguous uuid hits for {n} at row {t}"
                if ok:
                    i = ok[0]
                    present[n][t] = True
                    pose[n][t] = row[i + 2:i + 9]
                    if n in openables:
                        jp[n][t] = row[i + 15:i + 15 + nj[n]]
    # Kinematic-only objects (e.g. countertops) are never active, hence never serialized: static, pose = scene init.
    never = [n for n in present if not present[n].any()]
    for n in never:
        assert n not in openables, f"openable {n} never serialized"
        movables.remove(n)
        present.pop(n), pose.pop(n)
    assert all(present[n][0] for n in present), "row 0 must contain every serialized tracked object"

    out = {"T": T, "bad_uuid_hits": bad_hits, "never_serialized": np.array(never)}
    for n in openables + movables:
        idx = np.where(present[n], np.arange(T), 0)
        np.maximum.accumulate(idx, out=idx)  # carry forward last serialized row
        pose_cf = pose[n][idx]
        out[f"present/{n}"] = present[n]
        out[f"pose/{n}"] = pose_cf
        out[f"last_row/{n}"] = idx
        if n in openables:
            jp_cf = jp[n][idx]
            lim = limits[n.split("_")[-2]]["joints"]
            assert len(lim) == nj[n], f"joint count mismatch for {n}: asset {len(lim)} vs state {nj[n]}"
            lo = np.array([j["lower_rad"] for j in lim])
            hi = np.array([j["upper_rad"] for j in lim])
            thr = (1 - F_OPEN) * lo + F_OPEN * hi  # direction +1
            frac = (jp_cf - lo) / (hi - lo)
            out[f"joint_pos/{n}"] = jp_cf
            out[f"open_frac/{n}"] = frac.astype(np.float32)
            out[f"open/{n}"] = (jp_cf > thr).any(axis=1)
    out["meta"] = json.dumps({
        "raw": raw_path, "demo_group": group, "openables": openables, "movables": movables, "inst_to_name": inst_to_name,
        "og_version": sc["versions"]["omnigibson"], "n_state_rows": T, "rule": "OmniGibson Open, f=0.05, dir=+1, any-joint",
    })
    np.savez_compressed(out_path, **out)
    print(json.dumps({"T": T, "bad_uuid_hits": bad_hits, "openables": openables, "movables": movables,
                      "present_frac": {n: float(present[n].mean()) for n in present},
                      "open_frac_frames": {n: float(out[f"open/{n}"].mean()) for n in openables}}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
