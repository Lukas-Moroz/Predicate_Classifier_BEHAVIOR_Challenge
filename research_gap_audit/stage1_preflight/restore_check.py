"""Compare trusted snapshot state with independently restored OmniGibson task-67 state."""
import hashlib

import numpy as np

FRIDGE = "fridge_dszchb_0"
TUPPERWARE = "tupperware_231"


def registry(state):
    if len(state) != 1:
        raise ValueError("Restore validation requires one simulator scene")
    return next(iter(state.values()))["registry"]["object_registry"]


def values(value, size=None):
    if hasattr(value, "detach"):
        value = value.detach().cpu().numpy()
    result = np.asarray(value, dtype=float)
    if result.ndim != 1 or not result.size or not np.isfinite(result).all():
        raise ValueError("Expected finite vector state")
    if size is not None and result.size != size:
        raise ValueError(f"Expected {size} elements")
    return result


def signature(objects, robot, tracked_objects):
    pose = {}
    for name in tracked_objects:
        root = objects[name]["root_link"]
        pos, ori = values(root["pos"], 3), values(root["ori"], 4)
        norm = np.linalg.norm(ori)
        if not np.isclose(norm, 1, atol=1e-3):
            raise ValueError(f"Invalid orientation for {name}")
        pose[name] = {"pos": pos.tolist(), "ori": (ori / norm).tolist()}
    grip = objects[robot]["ag_obj_constraint_params"]
    held = {arm: params["target_obj"] for arm, params in grip.items() if params is not None}
    return {"object_pose": pose, "fridge_joint_pos": values(objects[FRIDGE]["joint_pos"]).tolist(), "held": held}


def compare(expected, actual, tolerances):
    if expected["held"] != actual["held"]:
        raise ValueError(f"Assisted grasp changed: {expected['held']} -> {actual['held']}")
    joints_before = values(expected["fridge_joint_pos"])
    joints_after = values(actual["fridge_joint_pos"], joints_before.size)
    joint_error = np.max(np.abs(joints_before - joints_after))
    if expected["object_pose"].keys() != actual["object_pose"].keys():
        raise ValueError("Tracked object sets differ")
    result = {"max_door_joint_delta_rad": float(joint_error), "objects": {}, "held": actual["held"]}
    if joint_error > tolerances["door_rad"]:
        raise ValueError(f"Refrigerator joint position changed by {joint_error:.6g} rad")
    for name, before in expected["object_pose"].items():
        after = actual["object_pose"][name]
        pos = np.linalg.norm(np.subtract(before["pos"], after["pos"]))
        dot = abs(np.dot(before["ori"], after["ori"]))
        angle = 2 * np.arccos(np.clip(dot, 0, 1))
        if pos > tolerances["position_m"] or angle > tolerances["orientation_rad"]:
            raise ValueError(f"Pose drift for {name}: {pos:.6g} m and {angle:.6g} rad")
        result["objects"][name] = {"position_delta_m": float(pos), "orientation_delta_rad": float(angle)}
    return result


def check_snapshot(path, sha256, make_evaluator, restore, dump_state, tolerances, tracked_objects=(FRIDGE, TUPPERWARE)):
    """Use one fresh, already reset evaluator per context and run zero follower actions.

    The caller supplies the writer-compatible pinned runtime and evaluator factory.
    This must be called only for team-trusted snapshots.
    """
    import torch

    if not {FRIDGE, TUPPERWARE} <= set(tracked_objects):
        raise ValueError("Track the fridge and tupperware on every restore")
    for key in ("door_rad", "position_m", "orientation_rad"):
        if not np.isfinite(tolerances[key]) or tolerances[key] <= 0:
            raise ValueError(f"Missing positive tolerance for {key}")

    with path.open("rb") as snapshot:
        if hashlib.file_digest(snapshot, "sha256").hexdigest() != sha256:
            raise ValueError("Snapshot hash mismatch")
        snapshot.seek(0)
        source = registry(torch.load(snapshot, map_location="cpu", weights_only=False))

    captures = []
    for _ in range(2):
        with make_evaluator() as evaluator:
            runtime_robot = evaluator.robot.name
            source_robot = runtime_robot
            if source_robot not in source:
                candidates = [key for key in source if key == "robot" or key.startswith("robot_")]
                if len(candidates) != 1:
                    raise ValueError("Cannot resolve snapshot robot identity")
                source_robot = candidates[0]
            expected = signature(source, source_robot, tracked_objects)
            restore(evaluator, str(path), do_regrasp=False)
            actual = signature(registry(dump_state(serialized=False)), runtime_robot, tracked_objects)
            live_held = {arm: obj.name for arm, obj in evaluator.robot._ag_obj_in_hand.items() if obj is not None}
            active_joints = {arm for arm, joint in evaluator.robot._ag_obj_constraints.items()
                             if joint is not None and joint.IsValid()}
            if live_held != actual["held"] or active_joints != live_held.keys():
                raise ValueError("Runtime assisted-grasp objects, joints, and constraint state disagree")
            captures.append((actual, compare(expected, actual, tolerances)))
    return {"snapshot_sha256": sha256, "do_regrasp": False, "tolerances": tolerances, "serialized": expected,
            "restores": [{"state": state, "comparison": delta} for state, delta in captures],
            "repeat_comparison": compare(captures[0][0], captures[1][0], tolerances)}
