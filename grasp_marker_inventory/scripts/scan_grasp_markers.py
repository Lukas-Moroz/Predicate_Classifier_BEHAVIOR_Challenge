"""Read-only scan of BEHAVIOR raw HDF5 demonstrations for the serialized assisted-grasp (AG) block.

What is searched (OmniGibson robots/robot.py, commit 11959d0f7, 2026-04-19, first released in v3.9.0):
    Robot.serialize() appends, for EVERY arm that currently holds an assisted grasp, a 19-float block
        [_AG_MAGIC, arm_idx, obj_uuid, link_idx, parent_pos(3), parent_orn(4), child_pos(3), child_orn(4), joint_type]
    with _AG_MAGIC = 1e8 + 123456 (exactly representable in float32). Arms that are not grasping write nothing,
    so a recording made with AG-serializing code contains the marker only on frames where something is held.
    Robot.deserialize() reads blocks while state[idx] == _AG_MAGIC; recordings without it load with no grasp.

The HDF5 layout follows OmniGibson envs/hdf5_data_wrapper.py:
    data.attrs: config (json), scene_file (json), n_episodes, n_steps
    data/demo_<k>/state        (T, S_max) float32, zero-padded;  data/demo_<k>/state_size (T,)
    data/demo_<k>/action       (T, A)
    data/demo_<k>/rollbacks/<step_k-i>/{state,state_size,action}   (only if keep_checkpoint_rollback_data=True)

Every marker hit is validated structurally (integral arm_idx in {0,1}, integral uuid < 1e8, integral link_idx,
unit-norm parent/child quaternions, joint_type in {0,1}) before it is counted. The grasped object's uuid is
mapped to its name with OmniGibson's own rule uuid = float32(md5(name) mod 1e8) over the objects in
data.attrs["scene_file"].

Nothing is written to the input files (opened with mode "r"). No simulator, no GPU.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys

import h5py
import numpy as np

AG_MAGIC = np.float32(1e8 + 123456)
AG_BLOCK = 19  # magic + arm_idx + 17 payload floats
ACTION_DIM_R1PRO = 23
GRIPPER_ACTION_IDX = {"left": 14, "right": 22}  # eval/utils/eval_utils.py ACTION_QPOS_INDICES["R1Pro"]
CHUNK = 256


def omnigibson_uuid(name):
    """Re-implementation of omnigibson.utils.python_utils.get_uuid(name, deterministic=True)."""
    val = int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)
    return int(np.float32(val))


def load_scene_objects(data_grp):
    """{uuid: (name, category, fixed_base)} from the recorded initial scene file."""
    out = {}
    try:
        scene = json.loads(data_grp.attrs["scene_file"])
        init_info = scene["objects_info"]["init_info"]
    except Exception:
        return out
    for name, info in init_info.items():
        args = info.get("args", {})
        out[omnigibson_uuid(name)] = (name, args.get("category"), bool(args.get("fixed_base", False)))
    return out


def add_transition_objects(grp, objects):
    """Objects created mid-episode by transition rules (e.g. sliced halves) are listed in the group's
    'transitions' attribute; they are absent from the initial scene file. Returns an extended copy of @objects."""
    out = dict(objects)
    try:
        tr = json.loads(grp.attrs["transitions"])
    except Exception:
        return out
    for t in tr.values():
        for info in t.get("objects", {}).get("add", []):
            args = info.get("args", {})
            name = args.get("name")
            if name:
                out[omnigibson_uuid(name)] = (name, args.get("category"), bool(args.get("fixed_base", False)))
    return out


def grasping_mode_from_config(data_grp):
    try:
        cfg = json.loads(data_grp.attrs["config"])
        robots = cfg.get("robots") or []
        return ";".join(str(r.get("grasping_mode")) for r in robots) or "none"
    except Exception:
        return "unreadable"


def valid_block(row, i, size):
    if i + AG_BLOCK > size:
        return None
    b = row[i : i + AG_BLOCK].astype(np.float64)
    arm, uuid, link, jt = b[1], b[2], b[3], b[18]
    if arm not in (0.0, 1.0) or jt not in (0.0, 1.0):
        return None
    if uuid != np.floor(uuid) or not (0 <= uuid < 1e8) or link != np.floor(link) or link < 0:
        return None
    if abs(np.linalg.norm(b[7:11]) - 1) > 1e-3 or abs(np.linalg.norm(b[14:18]) - 1) > 1e-3:
        return None
    return int(arm), int(uuid), int(link), int(jt)


def scan_traj(grp, objects):
    """Scan one trajectory group (demo or rollback). Returns a dict of counts and segments."""
    objects = add_transition_objects(grp, objects)
    state, sizes = grp["state"], grp["state_size"][()]
    T = state.shape[0]
    raw_hits = valid_blocks = 0
    per_frame = [dict() for _ in range(T)]  # frame -> {arm: (uuid, link, jt)}
    for start in range(0, T, CHUNK):
        block = state[start : start + CHUNK]
        rows, cols = np.nonzero(block == AG_MAGIC)
        raw_hits += len(rows)
        for r, c in zip(rows.tolist(), cols.tolist()):
            t = start + r
            v = valid_block(block[r], c, int(sizes[t]))
            if v is not None:
                valid_blocks += 1
                per_frame[t][v[0]] = v[1:]
    # Segments: maximal runs of frames where an arm holds the same (uuid, link, jt)
    segments = []
    for arm in (0, 1):
        cur, s0 = None, None
        for t in range(T + 1):
            g = per_frame[t].get(arm) if t < T else None
            if g != cur:
                if cur is not None:
                    segments.append((arm, s0, t - 1, cur))
                cur, s0 = g, t
    frames_any = sum(1 for f in per_frame if f)
    pickup = articulation = unknown = 0
    pickup_frames = 0
    held_names = set()
    for arm, s, e, (uuid, link, jt) in segments:
        name, cat, fixed = objects.get(uuid, (None, None, None))
        if name is None:
            unknown += 1
        elif jt == 0 and not fixed:  # FixedJoint on a movable object = object pickup / carry
            pickup += 1
            pickup_frames += e - s + 1
            held_names.add(name)
        else:  # SphericalJoint (moving link, e.g. handle) or a fixed-base object
            articulation += 1
    out = {
        "frames": T,
        "raw_marker_hits": raw_hits,
        "valid_marker_blocks": valid_blocks,
        "frames_with_valid_marker": frames_any,
        "grasp_segments": len(segments),
        "pickup_segments": pickup,
        "pickup_frames": pickup_frames,
        "articulation_segments": articulation,
        "unresolved_segments": unknown,
        "picked_objects": ";".join(sorted(held_names)),
    }
    # Gripper command proxy (independent of the marker): frames where the gripper action is in the lower half of
    # its observed range for that trajectory. Only computed when the action has the R1Pro challenge layout.
    act = grp["action"]
    if act.ndim == 2 and act.shape[1] == ACTION_DIM_R1PRO:
        a = act[()]
        for arm, idx in GRIPPER_ACTION_IDX.items():
            g = a[:, idx]
            lo, hi = float(g.min()), float(g.max())
            out[f"{arm}_gripper_action_min"] = round(lo, 4)
            out[f"{arm}_gripper_action_max"] = round(hi, 4)
            out[f"{arm}_gripper_lowerhalf_frames"] = int(np.sum(g < (lo + hi) / 2)) if hi > lo else 0
    out["action_dim"] = int(act.shape[1]) if act.ndim == 2 else -1
    return out


def task_id_from_path(path):
    m = re.search(r"task-(\d{4})", path)
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rawdata-root", required=True, help="directory containing task-XXXX/episode_*.hdf5")
    ap.add_argument("--task-jsonl", required=True, help="2026-challenge-task-instances/metadata/task.jsonl")
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()

    tasks = {}
    with open(args.task_jsonl) as f:
        for line in f:
            r = json.loads(line)
            tasks[r["task_index"]] = r["task_name"]

    files = []
    for root, _, names in os.walk(args.rawdata_root):
        files += [os.path.join(root, n) for n in names if n.endswith(".hdf5")]
    files.sort()

    rows = []
    for path in files:
        tid = task_id_from_path(path)
        base = {
            "file": os.path.relpath(path, args.rawdata_root),
            "task_index": tid,
            "task_name": tasks.get(tid),
            "cohort": "original_50" if tid is not None and tid < 50 else ("new_50" if tid is not None else "unknown"),
            "bytes": os.path.getsize(path),
        }
        try:
            with h5py.File(path, "r") as h:
                data = h["data"]
                objects = load_scene_objects(data)
                gmode = grasping_mode_from_config(data)
                demos = sorted((k for k in data.keys() if k.startswith("demo_")), key=lambda k: int(k.split("_")[1]))
                for k, dname in enumerate(demos):
                    grp = data[dname]
                    r = dict(base, demo=dname, kind="demo", replayed_by_replay_obs=(k == len(demos) - 1),
                             grasping_mode=gmode)
                    r.update(scan_traj(grp, objects))
                    rows.append(r)
                    if "rollbacks" in grp:
                        for rb in sorted(grp["rollbacks"].keys()):
                            rr = dict(base, demo=f"{dname}/rollbacks/{rb}", kind="rollback",
                                      replayed_by_replay_obs=False, grasping_mode=gmode)
                            rr.update(scan_traj(grp["rollbacks"][rb], objects))
                            rows.append(rr)
        except Exception as e:  # unreadable file: record it, never skip silently
            rows.append(dict(base, demo="", kind="error", error=f"{type(e).__name__}: {e}"))

    cols = []
    for r in rows:
        cols += [k for k in r if k not in cols]
    with open(args.out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"scanned {len(files)} files -> {len(rows)} trajectory rows -> {args.out_csv}")


if __name__ == "__main__":
    sys.exit(main())
