"""CPU-only fixture for preflight checks. No simulator, live RPC, or follower actions."""
import argparse
from copy import deepcopy
import hashlib
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory

import torch

from planner_parity import FOLLOWER, PHASE_START, TASK, TOTAL_CAP, WARMUP_TICKS, check_trace, golden, smoke, step
from restore_check import FRIDGE, TUPPERWARE, check_snapshot


def require_rejection(check, message):
    try:
        check()
    except ValueError as error:
        if message not in str(error):
            raise
    else:
        raise AssertionError(f"Expected rejection containing {message!r}")


def test_replay(repo):
    cls, plan = golden(repo)
    print(smoke(cls, plan))
    planner = cls(plan)
    digest = "0" * 64
    trace = {"metadata": {
        "task": TASK, "follower": FOLLOWER, "plan_mode": "client_prompt",
        "server_planner_enabled": False, "phase_done_enabled": False, "time_warp": 2,
        "phase_start": PHASE_START, "control_hz": 30, "total_cap_ticks": TOTAL_CAP, "warmup_ticks": WARMUP_TICKS,
        "snapshot_sha256": digest, "checkpoint_sha256": digest, "serving_image_digest": digest,
        "wrapper_sha256": digest,
    }, "requests": []}
    origin = consumed = None
    for tick in range(1, 1391):
        proprio = [0] * 61
        phase, prompt, reason = step(planner, proprio)
        inferred = None
        if tick > WARMUP_TICKS and (tick - WARMUP_TICKS - 1) % 16 == 0:
            origin, inferred, consumed = tick, prompt, prompt
        trace["requests"].append({"control_tick": tick, "proprio": proprio, "phase": phase, "prompt": prompt,
                                  "routed_prompt": prompt, "inference_prompt": inferred, "consumed_prompt": consumed,
                                  "action_origin_tick": origin, "reason": reason})
    assert check_trace(cls, plan, trace)["phases"] == [18, 19, 20]
    trace["metadata"]["phase_done_enabled"] = True
    require_rejection(lambda: check_trace(cls, plan, trace), "phase_done_enabled")
    trace["metadata"]["phase_done_enabled"] = False
    boundary = trace["requests"][889]
    assert boundary["consumed_prompt"] == plan[0]["label"] and boundary["routed_prompt"] == plan[1]["label"]
    boundary["routed_prompt"] = plan[0]["label"]
    require_rejection(lambda: check_trace(cls, plan, trace), "diverged at tick 890")
    boundary["routed_prompt"] = plan[1]["label"]
    boundary["consumed_prompt"] = plan[1]["label"]
    require_rejection(lambda: check_trace(cls, plan, trace), "Queued action provenance")
    print("Synthetic trace checks warm-up, rejects phase_done and prompt-routing errors, and preserves queued actions.")


def test_restore():
    pose = {"pos": [0, 0, 0], "ori": [0, 0, 0, 1]}
    source = {FRIDGE: {"root_link": pose, "joint_pos": [.2, 0]}, TUPPERWARE: {"root_link": pose},
              "robot": {"ag_obj_constraint_params": {"left": {"target_obj": TUPPERWARE}}}}
    live = deepcopy(source)
    robot = SimpleNamespace(name="robot", _ag_obj_in_hand={"left": SimpleNamespace(name=TUPPERWARE)},
                            _ag_obj_constraints={"left": SimpleNamespace(IsValid=lambda: True)})
    calls = []

    @contextmanager
    def evaluator():
        yield SimpleNamespace(robot=robot)

    def restore(_evaluator, _path, do_regrasp):
        calls.append(do_regrasp)

    def dump_state(serialized):
        assert serialized is False
        return {0: {"registry": {"object_registry": live}}}

    with TemporaryDirectory() as work:
        path = Path(work) / "trusted_synthetic.pt"
        torch.save({0: {"registry": {"object_registry": source}}}, path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        tolerances = {"door_rad": .001, "position_m": .001, "orientation_rad": .001}

        def check():
            return check_snapshot(path, digest, evaluator, restore, dump_state, tolerances)

        assert len(check()["restores"]) == 2 and calls == [False, False]
        live[FRIDGE]["joint_pos"] = [.3, 0]
        require_rejection(check, "joint position changed")
        live[FRIDGE]["joint_pos"] = source[FRIDGE]["joint_pos"]
        live[TUPPERWARE]["root_link"] = {"pos": [.1, 0, 0], "ori": [0, 0, 0, 1]}
        require_rejection(check, "Pose drift")
        live[TUPPERWARE]["root_link"] = pose
        robot._ag_obj_constraints.clear()
        require_rejection(check, "assisted-grasp")
    print("Synthetic restore accepts two equivalent restores and rejects door, pose and grasp changes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args()
    test_replay(args.repo)
    test_restore()
