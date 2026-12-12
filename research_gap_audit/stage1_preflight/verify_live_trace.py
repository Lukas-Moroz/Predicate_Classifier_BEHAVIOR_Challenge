"""Join live simulator and shipped server traces and audit boundary/action timing."""
import argparse
import json
import re

import numpy as np
from pathlib import Path

from planner_parity import PHASE_END, WARMUP_TICKS, check_trace, golden
from stage1_controller import HOLD_TICKS, Observation, PhaseController


def verify(repo, client, server):
    cls, plan = golden(repo)
    meta = client["metadata"]
    requests = client["requests"]
    if len(requests) != len(server) or not requests:
        raise ValueError("Expected exactly one server request for every executed control tick")
    if meta["arm"] == "A":
        golden_rows = [{**row, **reply} for row, reply in zip(requests, server, strict=True)]
        check_trace(cls, plan, {"metadata": meta, "requests": golden_rows})
    controller = PhaseController(cls(plan), meta["arm"], "phase_start")
    origins, timing, holds = {}, [], []
    for tick, (row, reply) in enumerate(zip(requests, server, strict=True), 1):
        if (row["control_tick"] != tick or reply["control_tick"] != tick or
                row["sim_episode_steps_before_action"] != tick - 1):
            raise ValueError(f"Tick mismatch at {tick}")
        expected = controller.update(row["proprio"], Observation(**row["observed"]))
        if any(row[key] != value for key, value in expected.items()):
            raise ValueError(f"Phase-control mismatch at {tick}")
        if reply["routed_prompt"] != row["prompt"] or len(row["executed_action"]) != 23:
            raise ValueError(f"Server prompt or executed action mismatch at {tick}")
        if row["reason"] == "hold_start":
            holds.append({"phase": row["phase"], "start_tick": tick, "expiry_tick": row["hold_expiry"]})
        if row["phase"] != row["outgoing_phase"]:
            timing.append({"phase": row["phase"], "boundary_tick": tick, "first_new_action_tick": None})
        origin = reply["action_origin_tick"]
        if tick <= WARMUP_TICKS:
            if reply["kind"] != "warmup" or any(reply[k] is not None for k in
                                                 ("inference_prompt", "consumed_prompt", "action_origin_tick")):
                raise ValueError(f"Warm-up mismatch at {tick}")
            continue
        if reply["kind"] == "inference":
            if origin != tick or reply["inference_prompt"] != row["prompt"]:
                raise ValueError(f"Inference prompt mismatch at {tick}")
            origins[tick] = (row["phase"], row["prompt"])
        elif reply["kind"] != "queued" or reply["inference_prompt"] is not None:
            raise ValueError(f"Unexpected request kind at {tick}")
        if origin not in origins or origins[origin][1] != reply["consumed_prompt"]:
            raise ValueError(f"Executed action origin mismatch at {tick}")
        if timing and timing[-1]["phase"] == origins[origin][0] and timing[-1]["first_new_action_tick"] is None:
            timing[-1]["first_new_action_tick"] = tick
            timing[-1]["queue_lag_ticks"] = tick - timing[-1]["boundary_tick"]
    if [e["phase"] for e in timing if e["first_new_action_tick"] is not None] != [19, PHASE_END]:
        raise ValueError("Need live executed-action evidence for both boundaries")
    for hold in holds:
        expiry = hold["expiry_tick"]
        if expiry - hold["start_tick"] != HOLD_TICKS[hold["phase"]] or expiry > len(requests):
            raise ValueError("Hold did not complete its full window")
        if requests[expiry - 1]["reason"] != "hold_expired":
            raise ValueError("Hold expiry was not the forced advance")
    if meta["arm"] == "C" and not holds:
        raise ValueError("No real false-boundary hold observed")
    return {"status": "pass", "arm": meta["arm"], "metadata": meta, "requests": len(requests),
            "boundaries": timing, "holds": holds}


def compare_matched(a, c):
    common = ("snapshot_sha256", "seed", "serving_image_digest", "checkpoint_sha256", "server_sha256",
              "wrapper_sha256", "control_hz", "time_warp", "total_cap_ticks", "warmup_ticks")
    if {a["metadata"]["arm"], c["metadata"]["arm"]} != {"A", "C"}:
        raise ValueError("Expected matched A and C traces")
    if any(a["metadata"][k] != c["metadata"][k] for k in common):
        raise ValueError("Matched-run settings differ")
    matched, equal_action, max_delta, common_prefix = 0, 0, 0.0, 0
    first_different_prompt = None
    for left, right in zip(a["requests"], c["requests"]):
        if left["prompt"] != right["prompt"]:
            first_different_prompt = left["control_tick"]
            break
        common_prefix += 1
        if left["input_signature"] == right["input_signature"]:
            matched += 1
            delta = float(np.max(np.abs(np.subtract(left["executed_action"], right["executed_action"]))))
            max_delta = max(max_delta, delta)
            equal_action += delta == 0
    return {"status": "pass" if common_prefix > WARMUP_TICKS and matched == equal_action == common_prefix else "no-go",
            "common_prefix_ticks": common_prefix, "matching_input_ticks_before_prompt_split": matched, "identical_action_ticks": equal_action,
            "max_action_delta_on_matching_inputs": max_delta if matched else None,
            "first_different_command_tick": first_different_prompt}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("client", type=Path)
    parser.add_argument("server", type=Path)
    parser.add_argument("--matched-client", type=Path, help="Compare matched settings and pre-divergence actions")
    parser.add_argument("--server-log", type=Path, help="Prove this trace used session zero on a fresh server")
    args = parser.parse_args()
    client = json.loads(args.client.read_text())
    server = [json.loads(line) for line in args.server.read_text().splitlines()]
    result = verify(args.repo, client, server)
    if args.server_log:
        opened = re.findall(r"\[session (\d+)\].*opened; fresh wrapper", args.server_log.read_text())
        result["rng_session"] = {"status": "pass" if opened == ["0"] else "no-go", "opened": opened}
    if args.matched_client:
        result["matched_inputs"] = compare_matched(client, json.loads(args.matched_client.read_text()))
    print(json.dumps(result, indent=2))
