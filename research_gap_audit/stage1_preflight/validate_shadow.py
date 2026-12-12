"""Audit true phase transitions and successful-demo durations from trusted live shadow traces."""
import argparse
import json
from pathlib import Path
from statistics import median

from planner_parity import PROTOCOL, TASK
from stage1_controller import HOLD_TICKS


def endpoint_truth(phase, rows):
    if phase in (18, 20):
        return [r["open"] if phase == 18 or r["open"] is None else not r["open"] for r in rows]
    held_at_entry = rows[0]["held"]
    start = None
    result = []
    for tick, row in enumerate(rows):
        if held_at_entry is False or row["inside"] is False or row["held"] is True:
            start = None
            truth = False
        elif any(v is None for v in (held_at_entry, row["inside"], row["held"])):
            start = truth = None
        else:
            start = tick if start is None else start
            truth = tick - start >= PROTOCOL["phase19_release_dwell_ticks"]
        result.append(truth)
    return result


def assess(data):
    durations = {18: [], 19: []}
    evidence, ids = [], set()
    for trace in data:
        if trace["task"] != TASK or not trace["writer_build_id"] or trace["writer_build_id"] != trace["runtime_build_id"]:
            raise ValueError("Need task-67 demo trace from the exact writer runtime")
        demo = trace["demo_id"]
        if not demo or demo in ids or not trace["source_uri"] or not trace["capture_sha256"]:
            raise ValueError("Need distinct attributable live shadow captures")
        ids.add(demo)
        for phase in (18, 19, 20):
            rows = trace["phases"][str(phase)]
            if len(rows) < 2 or any(b["tick"] != a["tick"] + 1 for a, b in zip(rows, rows[1:])):
                raise ValueError("Expected contiguous live shadow ticks per phase")
            truth = endpoint_truth(phase, rows)
            valid = truth[0] is False and truth[-1] is True and None not in truth
            if phase == 18:
                valid &= rows[0]["held"] is True
            witness = [j["joint"] for j in rows[-1]["fridge_joints"]["open_evidence"] if j["satisfies"]]
            if phase == 18 and valid and not witness:
                raise ValueError("Live OPEN needs a satisfying refrigerator joint")
            ticks = len(rows) - 1
            if valid and phase in durations:
                durations[phase].append(ticks)
            evidence.append({"demo": demo, "phase": phase, "entry": truth[0], "end": truth[-1],
                             "transition_verified": valid, "duration_ticks": ticks,
                             "unknown_ticks": truth.count(None), "end_open_witness": witness})
    medians = {phase: median(samples) if samples else None for phase, samples in durations.items()}
    complete = len(ids) >= 2 and all(row["transition_verified"] for row in evidence)
    reported_seconds = {18: 23, 19: 10.6}
    reported_precision_match = all(
        ticks is not None and round(ticks / PROTOCOL["control_hz"], 0 if phase == 18 else 1)
        == reported_seconds[phase] for phase, ticks in medians.items()
    )
    return {"status": "pass" if complete and reported_precision_match else "no-go",
            "protocol": PROTOCOL["version"], "demo_count": len(ids), "evidence": evidence,
            "successful_duration_median_ticks": medians, "agrees_at_reported_precision": reported_precision_match,
            "locked_hold_ticks": HOLD_TICKS}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shadow_trace", type=Path)
    args = parser.parse_args()
    report = assess(json.loads(args.shadow_trace.read_text()))
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit("Real shadow evidence has not cleared the protocol.")
