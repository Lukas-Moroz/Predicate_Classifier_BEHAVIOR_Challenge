"""Contact-enabled task-67 restore and single-chain parity checks on an approved runtime."""
import argparse
from contextlib import contextmanager
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path

from planner_parity import FOLLOWER, PHASE_START, TASK, TOTAL_CAP, WARMUP_TICKS, check_trace, golden
from restore_check import FRIDGE, TUPPERWARE, check_snapshot
from stage1_controller import Observation, PhaseController

AMD64 = "sha256:cc385ef742251649a1259621f4fe255ecb6019b460b9e7d757ee38771fdf4968"
HANDOFF_DIGESTS = ("checkpoint_sha256", "wrapper_sha256", "server_sha256")
PINNED_MODULES = {
    "omnigibson.eval.step_evaluator": "699c35273962f0e81b068a0ac2ffa077cbd7bbe721de4150e28db6e139f833f3",
    "omnigibson.eval.evaluator": "7c66958717945b7c2f618cb6d779828ebcd945c4c4968193360d787f576cb4e5",
    "omnigibson.eval.policies": "0cd0cfc05c208182476677e3af46fa80cc4a4886140ce7beba6d0f873332f0a4",
}
REWIND_HASH = "c90fc49a17847097f161793f30ae86d8b9d92cc1c2c16375c27c8998470870ba"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def json_write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def validate_spec(spec):
    if spec["task"] != TASK or spec["start_type"] not in {"phase_start", "failed_open"} or spec["phase"] != 18:
        raise ValueError("Expected a real task-67 phase-18 preflight snapshot")
    if not spec["writer_version"] or not spec["runtime_version"] or not spec["snapshot_uri"].startswith("gs://behavior-26/"):
        raise ValueError("Need team-provided snapshot and runtime provenance")
    if (spec["writer_version"] != spec["runtime_version"] or not spec["writer_build_id"] or
            spec["writer_build_id"] != spec["runtime_build_id"]):
        raise ValueError("Exact snapshot writer/runtime version and build must match")
    snapshot = Path(spec["snapshot"])
    if digest(snapshot) != spec["snapshot_sha256"]:
        raise ValueError("Snapshot checksum mismatch")
    return snapshot


def scene_objects(evaluator):
    registry = evaluator.robot.scene.object_registry
    fridge, tupperware = (registry("name", name) for name in (FRIDGE, TUPPERWARE))
    if fridge is None or tupperware is None:
        raise ValueError("Task scene does not contain the expected fridge and tupperware")
    return fridge, tupperware


def observe(evaluator):
    from omnigibson.object_states import Inside, Open

    def truth(get_value):
        try:
            value = get_value()
            return None if value is None else bool(value)
        except (KeyError, AttributeError, RuntimeError):
            return None

    fridge, tupperware = scene_objects(evaluator)
    robot = evaluator.robot
    held = None
    if set(robot._ag_obj_in_hand) == set(robot.arm_names) == set(robot._ag_obj_constraints):
        active = {arm for arm, joint in robot._ag_obj_constraints.items() if joint is not None and joint.IsValid()}
        occupied = {arm for arm, obj in robot._ag_obj_in_hand.items() if obj is not None}
        if active == occupied:
            held = any(obj is tupperware for obj in robot._ag_obj_in_hand.values())
    return Observation(truth(lambda: fridge.states[Open].get_value()),
                       truth(lambda: tupperware.states[Inside].get_value(fridge)), held)


def fridge_joint_evidence(evaluator):
    from omnigibson.object_states import Open
    from omnigibson.object_states.open_state import _compute_joint_threshold, _is_in_range

    fridge, _ = scene_objects(evaluator)
    both_sides, selected, directions = fridge.states[Open].relevant_joints_info
    positions = {joint.name: float(joint.get_state()[0]) for joint in fridge.joints.values()}
    eligibility = []
    for side in ([1, -1] if both_sides else [1]):
        for joint, direction in zip(selected, directions, strict=True):
            cutoff, open_end, _ = _compute_joint_threshold(joint, direction * side)
            position = positions[joint.name]
            eligibility.append({"joint": joint.name, "side": side, "position": position,
                                "threshold": float(cutoff), "open_end": float(open_end),
                                "satisfies": bool(_is_in_range(position, cutoff, open_end))})
    return {"all_joint_positions": positions, "both_sides": bool(both_sides), "open_evidence": eligibility}


def build_runtime(args, spec, live):
    import omnigibson as og
    from omegaconf import OmegaConf
    from omnigibson.eval.eval import _refresh_obs
    from omnigibson.eval.utils.eval_utils import seed_everything
    from omnigibson.macros import gm

    if og.__version__ != spec["runtime_version"]:
        raise ValueError(f"Unexpected OmniGibson version {og.__version__}")
    if digest(Path(args.rewind.__file__)) != REWIND_HASH:
        raise ValueError("Snapshot restore helper differs from audited revision")
    for name, expected in PINNED_MODULES.items():
        module = importlib.import_module(name)
        if digest(Path(module.__file__)) != expected:
            raise ValueError(f"Unexpected evaluator source for {name}")
    from omnigibson.eval.step_evaluator import StepEvaluator

    gm.HEADLESS = True
    gm.RENDER_VIEWER_CAMERA = False
    seed = seed_everything(args.seed)
    if live:
        model = {"_target_": "omnigibson.eval.policies.WebsocketPolicy", "host": args.host, "port": args.port,
                 "task_name": TASK, "allow_reconnect": False, "action_chunk_size": 0}
    else:
        model = {"_target_": "omnigibson.eval.policies.LocalPolicy", "action_dim": 23}
    cfg = OmegaConf.create({
        "env_wrapper": {"_target_": spec["env_wrapper"]}, "policy_name": "websocket" if live else "local",
        "model": model, "headless": True, "partial_scene_load": True,
        "legacy_rooms": spec["legacy_rooms"], "max_steps": TOTAL_CAP, "write_video": False,
        "mode": spec["instance_mode"], "seed": seed, "num_envs": 1, "task": {"name": TASK},
        "robot": OmegaConf.load(spec["robot_config"]),
    })

    @contextmanager
    def open_evaluator():
        with StepEvaluator(cfg) as evaluator:
            evaluator.reset()
            evaluator.load_task_instance(int(spec["instance_id"]))
            evaluator.reset()
            _refresh_obs(evaluator)
            args.rewind.capture_initial_objects(evaluator)
            scene_objects(evaluator)
            yield evaluator

    return og, open_evaluator


def restore_run(args, spec, snapshot):
    og, open_evaluator = build_runtime(args, spec, False)
    with open_evaluator() as evaluator:
        predicates, joints = [], []

        @contextmanager
        def reset_evaluator():
            args.rewind.reset_objects_to_initial(evaluator, verbose=False)
            evaluator.reset()
            yield evaluator

        def restore_and_observe(evaluator, path, do_regrasp):
            args.rewind.restore(evaluator, path, do_regrasp=do_regrasp)
            if int(evaluator.env.episode_steps[0]) != 0:
                raise ValueError("Restored attempt inherited a nonzero simulator episode clock")
            predicates.append(vars(observe(evaluator)))
            joints.append(fridge_joint_evidence(evaluator))

        result = check_snapshot(snapshot, spec["snapshot_sha256"], reset_evaluator, restore_and_observe,
                                og.sim.dump_state, spec["tolerances"])
    if len(predicates) != 2 or predicates[0] != predicates[1] or None in predicates[0].values():
        raise ValueError(f"Restored predicate and attachment observations disagree or are unknown: {predicates}")
    return {"status": "pass", "task": TASK, "start_type": spec["start_type"], "instance_id": spec["instance_id"],
            "source_uri": spec["snapshot_uri"], "runtime_version": spec["runtime_version"],
            "predicate_observations": predicates, "fridge_joints": joints,
            "writer_build_id": spec["writer_build_id"], **result}


def input_signature(evaluator):
    obs = evaluator.obs
    keys = ["robot_r1::proprio", "task_id"]
    keys.extend(evaluator.robot_camera_names[role] + "::rgb" for role in ("head", "left_wrist", "right_wrist"))
    depth = evaluator.robot_camera_names["head"] + "::depth_linear"
    if depth in obs:
        keys.append(depth)
    result = {}
    for key in keys:
        array = obs[key].detach().cpu().contiguous().numpy()
        result[key] = hashlib.sha256(array.tobytes()).hexdigest()
    return result


def policy_run(args, spec, snapshot):
    prior = json.loads(args.restore_report.read_text())
    expected = {"status": "pass", "snapshot_sha256": spec["snapshot_sha256"], "do_regrasp": False,
                "instance_id": spec["instance_id"], "runtime_version": spec["runtime_version"],
                "writer_build_id": spec["writer_build_id"]}
    if any(prior[key] != value for key, value in expected.items()):
        raise ValueError("Parity requires a matching successful real restore")
    server = json.loads(args.server_identity.read_text())
    if server["serving_image_digest"] != AMD64 or server["follower"] != FOLLOWER or server["seed"] != args.seed:
        raise ValueError("Shipped follower identity or seed is mismatched")
    for key in HANDOFF_DIGESTS:
        value = server[key]
        if len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value):
            raise ValueError(f"Missing verified {key}")
    planner_type, phases = golden(args.repo)
    control = PhaseController(planner_type(phases), args.arm, spec["start_type"])
    og, open_evaluator = build_runtime(args, spec, True)
    records = []
    with open_evaluator() as evaluator:
        args.rewind.restore(evaluator, str(snapshot), do_regrasp=False)
        if vars(observe(evaluator)) != prior["predicate_observations"][0]:
            raise ValueError("Parity initial predicate state differs from accepted restore")
        while True:
            episode_steps = int(evaluator.env.episode_steps[0])
            if episode_steps != control.tick:
                raise ValueError("Simulator episode clock does not match the fresh client request clock")
            proprio = evaluator.obs["robot_r1::proprio"].reshape(-1).tolist()
            if len(proprio) != 61:
                raise ValueError("The shipped request must carry 61-D proprio")
            obs = observe(evaluator)
            row = control.update(proprio, obs)
            evaluator.obs["subtask"] = row["prompt"]
            row["proprio"] = proprio
            row["sim_episode_steps_before_action"] = episode_steps
            row["observed"] = vars(obs)
            if row["nominal_reason"] or row["phase"] != row["outgoing_phase"]:
                row["fridge_joints"] = fridge_joint_evidence(evaluator)
            row["input_signature"] = input_signature(evaluator)
            terminated, truncated = evaluator.step()
            row["executed_action"] = evaluator.robot_action.detach().cpu().reshape(-1).tolist()
            row["terminated"], row["truncated"] = terminated, truncated
            records.append(row)
            if terminated or truncated or row["terminal_cap"]:
                break
        final = vars(observe(evaluator))
    metadata = {**server, "task": TASK, "plan_mode": "client_prompt", "snapshot_sha256": spec["snapshot_sha256"],
                "server_planner_enabled": False, "phase_done_enabled": False, "time_warp": 2, "control_hz": 30,
                "phase_start": PHASE_START, "total_cap_ticks": TOTAL_CAP, "warmup_ticks": WARMUP_TICKS,
                "arm": args.arm, "restore_report_sha256": digest(args.restore_report)}
    closure = control.phase == 20 and control.terminal_open_seen and final["open"] is False
    chain = (control.opened_in_phase18 and control.placement_succeeded and closure
             and final["inside"] is True and final["held"] is False)
    return {"metadata": metadata, "requests": records, "final": final,
            "closing_transition": closure, "short_chain_success": chain}


def main(args):
    spec = json.loads(args.spec.read_text())
    snapshot = validate_spec(spec)
    rewind_spec = importlib.util.spec_from_file_location("stage1_rewind", args.rewind_file)
    args.rewind = importlib.util.module_from_spec(rewind_spec)
    rewind_spec.loader.exec_module(args.rewind)
    args.output.mkdir()
    if args.mode == "restore":
        json_write(args.output / "restore.json", restore_run(args, spec, snapshot))
    else:
        json_write(args.output / "client.json", policy_run(args, spec, snapshot))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("restore", "parity"))
    for name in ("spec", "output", "repo", "rewind-file"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--arm", choices=("A", "C"), default="A")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--restore-report", type=Path)
    parser.add_argument("--server-identity", type=Path)
    args = parser.parse_args()
    if args.mode == "parity" and (not args.restore_report or not args.server_identity):
        parser.error("parity requires the real restore report and server identity")
    main(args)
