"""Replay the hash-verified shipped planner against a recorded client/server preflight trace."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

SOURCE = "f15b93a9e:challenge_experiments/phase_done/"
GOLDEN_SHA = "3bf624fe5d0f040e92e534c9fbe9512a85887141043be1677c724b7c98578c58"
TASK = "boxing_food_after_dinner"
FOLLOWER = "c_gp1k_999"
PHASE_START = 18
PHASE_END = 20
PROTOCOL = json.loads(Path(__file__).with_name("protocol_v2.json").read_text())
TOTAL_CAP = PROTOCOL["total_cap_ticks"]
WARMUP_TICKS = PROTOCOL["warmup_ticks"]


def golden(repo):
    def blob(name):
        return subprocess.check_output(["git", "-C", str(repo), "show", SOURCE + name])

    content = blob("phase_planner_ref.py").split(b"\n", 2)[2]
    if hashlib.sha256(content).hexdigest() != GOLDEN_SHA:
        raise ValueError("Shipped planner source hash mismatch")
    namespace = {}
    exec(compile(content, "phase_planner_golden.py", "exec"), namespace)
    phases = json.loads(blob("new50_phase_plans.json"))[TASK]["phases"][PHASE_START:PHASE_END + 1]
    return namespace["PhasePlanner"], phases


def step(planner, proprio):
    before = planner.k
    label = planner.step(proprio)
    return planner.k + PHASE_START, label, planner.last_reason if planner.k != before else None


def smoke(planner_type, phases):
    def positions(kind):
        planner = planner_type(phases)
        triggers = []
        for tick in range(TOTAL_CAP):
            local = round(planner.t_phase * 30) + 1
            proprio = np.zeros(61)
            if kind == "stop" and local == 1:
                proprio[0] = 0.1
            if kind == "invalid":
                proprio = np.full(1, np.nan)
            phase, _, reason = step(planner, proprio)
            if reason:
                triggers.append((phase, local, reason))
        return triggers

    timer = [(19, 890, "timer"), (20, 485, "timer")]
    for kind, expected in (("timer", timer), ("invalid", timer), ("stop", [(19, 511, "hold"), (20, 235, "hold")])):
        if positions(kind) != expected:
            raise ValueError(f"Golden planner diverged in {kind} fixture")
    # Exercise a full 30-sample quiet window with p10 already satisfied, and a later timer tie.
    for motion_tick, expected in ((511, (541, "hold")), (860, (890, "timer"))):
        planner = planner_type(phases)
        for tick in range(1, 891):
            proprio = np.zeros(61)
            if tick <= motion_tick:
                proprio[0] = 0.1
            _, _, reason = step(planner, proprio)
            if reason:
                break
        if (tick, reason) != expected:
            raise ValueError("Quiet window length or timer priority differs")
    return {"source_sha256": GOLDEN_SHA, "timer_ticks": [890, 485], "p10_stop_ticks": [511, 235],
            "quiet_window_ticks": 30, "timer_wins_tie": True, "final_label_is_sticky": True}


def check_trace(planner_type, phases, trace):
    meta = trace["metadata"]
    required = {
        "task": TASK, "follower": FOLLOWER, "plan_mode": "client_prompt",
        "server_planner_enabled": False, "phase_done_enabled": False, "time_warp": 2,
        "phase_start": PHASE_START, "control_hz": 30, "total_cap_ticks": TOTAL_CAP, "warmup_ticks": WARMUP_TICKS,
    }
    for key, expected in required.items():
        if meta[key] != expected:
            raise ValueError(f"{key}: expected {expected!r}, got {meta[key]!r}")
    for key in ("snapshot_sha256", "checkpoint_sha256", "serving_image_digest", "wrapper_sha256"):
        digest = meta[key].removeprefix("sha256:")
        if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise ValueError(f"No pinned {key}")

    planner = planner_type(phases)
    seen, inferred_phases = set(), set()
    inference_prompts = {}
    requests = trace["requests"]
    if not requests or len(requests) > TOTAL_CAP:
        raise ValueError("Trace length outside the shared budget")
    for tick, row in enumerate(requests, start=1):
        if row["control_tick"] != tick:
            raise ValueError(f"Nonconsecutive client request at tick {tick}")
        phase, prompt, reason = step(planner, row["proprio"])
        if (row["phase"], row["prompt"], row["routed_prompt"], row["reason"]) != (phase, prompt, prompt, reason):
            raise ValueError(f"Phase, prompt routing, or trigger diverged at tick {tick}")
        seen.add(phase)
        origin = row["action_origin_tick"]
        inferred = row["inference_prompt"]
        consumed = row["consumed_prompt"]
        if tick <= WARMUP_TICKS:
            if any(value is not None for value in (origin, inferred, consumed)):
                raise ValueError(f"Unexpected policy inference or queued action during warm-up at tick {tick}")
            continue
        if inferred is not None:
            if inferred != prompt or origin != tick:
                raise ValueError(f"New inference prompt or action origin diverged at tick {tick}")
            inference_prompts[tick] = inferred
            inferred_phases.add(phase)
        if origin not in inference_prompts or inference_prompts[origin] != consumed:
            raise ValueError(f"Queued action provenance diverged at tick {tick}")
    required_phases = set(range(PHASE_START, PHASE_END + 1))
    if seen != required_phases or inferred_phases != required_phases:
        raise ValueError("A complete parity trace with policy inference in all three phases is required")
    return {"requests": len(requests), "phases": sorted(seen), "image": meta["serving_image_digest"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--trace", type=Path, help="Instrumented Arm A parity trace as JSON")
    args = parser.parse_args()
    cls, plan = golden(args.repo)
    result = {"cpu_fixtures": smoke(cls, plan)}
    if args.trace:
        result["client_trace"] = check_trace(cls, plan, json.loads(args.trace.read_text()))
    print(json.dumps(result, indent=2))
