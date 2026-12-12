"""Freeze approved task-67 cohorts and calibration-only sham probabilities."""
import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import random

from run_preflight import AMD64, digest, json_write, validate_spec
from planner_parity import PROTOCOL
from stage1_controller import HOLD_TICKS, PHASE_CAPS


def checked_cohort(inputs, parity_paths, seeds, order_seed):
    counts, instances, hashes = Counter(), {}, set()
    rows = []
    for item in inputs:
        spec_file = Path(item["spec"]).resolve()
        report_file = Path(item["restore_report"]).resolve()
        spec = json.loads(spec_file.read_text())
        validate_spec(spec)
        verified = json.loads(report_file.read_text())
        for key in ("snapshot_sha256", "instance_id", "start_type", "runtime_version", "writer_build_id"):
            if spec[key] != verified[key]:
                raise ValueError(f"Restore report mismatch for {spec_file}: {key}")
        if verified["status"] != "pass" or verified["do_regrasp"] is not False or len(verified["restores"]) != 2:
            raise ValueError(f"Unvalidated snapshot {spec_file}")
        if verified["predicate_observations"][0]["held"] is not True:
            raise ValueError(f"Missing scoped tupperware attachment at entry: {spec_file}")
        group, instance, sha = item["cohort"], spec["instance_id"], spec["snapshot_sha256"]
        if sha in hashes or instance == 298 or instances.get(instance, group) != group:
            raise ValueError(f"Duplicate snapshot, planner-source demo, or split instance at {spec_file}")
        instances[instance] = group
        hashes.add(sha)
        counts[group, spec["start_type"]] += 1
        rows.append({"cohort": group, "stratum": spec["start_type"], "snapshot_sha256": sha, "instance_id": instance,
                     "runtime_version": spec["runtime_version"], "writer_build_id": spec["writer_build_id"], "spec": str(spec_file), "spec_sha256": digest(spec_file),
                     "restore_report": str(report_file), "restore_report_sha256": digest(report_file)})
    expected = {(group, kind): count for (group, count), kind in product(
        (("calibration", 4), ("paired", 8)), ("phase_start", "failed_open"))}
    if counts != expected or len(seeds) != 2 or len(set(seeds)) != 2:
        raise ValueError("Need the locked 8/16 cohorts with both strata and two distinct repeat seeds")
    if len({(row["runtime_version"], row["writer_build_id"]) for row in rows}) != 1:
        raise ValueError("The primary cohort requires one runtime version")

    reports = [json.loads(path.read_text()) for path in parity_paths]
    identity = {key: reports[0]["metadata"][key] for key in (
        "serving_image_digest", "checkpoint_sha256", "wrapper_sha256", "server_sha256")}
    if not all(r.get("rng_session", {}).get("status") == "pass" for r in reports):
        raise ValueError("Each live parity run requires a session-zero RNG report")
    if not any(r.get("matched_inputs", {}).get("status") == "pass" for r in reports):
        raise ValueError("Need identical matched follower inputs and actions through the first intervention")
    if identity["serving_image_digest"] != AMD64 or {r["arm"] for r in reports} != {"A", "C"}:
        raise ValueError("Need real A and C parity under the pinned image")
    paired_parity = defaultdict(set)
    for report in reports:
        if report["status"] != "pass" or any(report["metadata"][k] != v for k, v in identity.items()):
            raise ValueError("Live parity provenance is inconsistent")
        meta = report["metadata"]
        paired_parity[meta["snapshot_sha256"], meta["seed"]].add(report["arm"])
    if {"A", "C"} not in paired_parity.values():
        raise ValueError("Need an A/C parity pair on the same snapshot and seed")
    blocks = []
    rng = random.Random(order_seed)
    for row in sorted(rows, key=lambda r: (r["cohort"], r["snapshot_sha256"])):
        for seed in seeds:
            arms = ["C"] if row["cohort"] == "calibration" else ["A", "C", "D"]
            rng.shuffle(arms)
            blocks.append({**row, "seed": seed, "arms": arms})
    rng.shuffle(blocks)
    return {"schema": 2, "protocol": PROTOCOL["version"], "order_seed": order_seed, "seeds": seeds, "identity": identity,
            "phase_caps": PHASE_CAPS, "holds": HOLD_TICKS, "blocks": blocks,
            "live_parity_sha256": {str(p.resolve()): digest(p) for p in parity_paths}}


def freeze_sham(pairing, data, draw_seed):
    """Use phase as the only randomization stratum."""
    required = {(r["snapshot_sha256"], r["seed"])
                for r in pairing["blocks"] if r["cohort"] == "calibration"}
    paired_count = sum(r["cohort"] == "paired" for r in pairing["blocks"])
    if len(required) != 16 or paired_count != 32:
        raise ValueError("Need 16 calibration and 32 paired snapshot/seed blocks")
    seen, stats, distinct = set(), defaultdict(Counter), defaultdict(set)
    for attempt in data:
        key = attempt["snapshot_sha256"], attempt["seed"]
        if key not in required or key in seen or attempt["arm"] != "C" or attempt["cohort"] != "calibration":
            raise ValueError("Unexpected calibration attempt")
        seen.add(key)
        phases = set()
        for boundary in attempt["boundaries"]:
            phase, truth = boundary["phase"], boundary["truth"]
            if phase not in HOLD_TICKS or phase in phases or (truth is not None and type(truth) is not bool):
                raise ValueError("Unexpected nominal boundary")
            phases.add(phase)
            stats[phase]["total"] += 1
            if truth is False:
                stats[phase]["false"] += 1
                distinct[phase].add(key[0])
            if truth is None:
                stats[phase]["unknown"] += 1
    if seen != required:
        raise ValueError("Calibration ledger is incomplete")

    policies, failures = {}, []
    for phase in HOLD_TICKS:
        n, f, u = (stats[phase][key] for key in ("total", "false", "unknown"))
        probability = f / n if n else None
        expected = paired_count * f / len(required)
        if not n or u / n > PROTOCOL["unknown_nominal_rate_max"]:
            failures.append(f"Phase {phase}: unavailable or excessive unknown nominal states")
        if (expected < PROTOCOL["minimum_expected_paired_holds_per_phase"] or
                len(distinct[phase]) < PROTOCOL["minimum_distinct_calibration_hold_snapshots_per_phase"]):
            failures.append(f"Phase {phase}: insufficient hold exposure")
        offset = int.from_bytes(hashlib.sha256(f"{draw_seed}|{phase}".encode()).digest()[:8], "big")
        policies[str(phase)] = {"false": f, "total": n, "unknown": u, "probability": probability,
                                "expected_paired_holds": expected, "distinct_hold_snapshots": len(distinct[phase]),
                                "offset_bits": offset}
    return {"schema": 2, "protocol": PROTOCOL["version"], "draw_seed": draw_seed,
            "status": "no-go" if failures else "frozen", "failures": failures, "phases": policies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    pair = cmds.add_parser("pair")
    pair.add_argument("cohort", type=Path)
    pair.add_argument("output", type=Path)
    pair.add_argument("--shadow", type=Path, required=True)
    pair.add_argument("--parity", nargs="+", type=Path, required=True)
    pair.add_argument("--seeds", nargs=2, type=int, required=True)
    pair.add_argument("--order-seed", type=int, required=True)
    sham = cmds.add_parser("sham")
    sham.add_argument("pairing", type=Path)
    sham.add_argument("calibration", type=Path)
    sham.add_argument("output", type=Path)
    sham.add_argument("--draw-seed", type=int, required=True)
    args = parser.parse_args()
    if args.command == "pair":
        shadow = json.loads(args.shadow.read_text())
        if shadow["protocol"] != PROTOCOL["version"] or shadow["status"] != "pass":
            raise ValueError("Real successful-demonstration shadow evidence has not cleared this protocol")
        report = checked_cohort(json.loads(args.cohort.read_text()), args.parity, args.seeds, args.order_seed)
        report["cohort_sha256"] = digest(args.cohort)
        report["shadow_sha256"] = digest(args.shadow)
    else:
        pairing = json.loads(args.pairing.read_text())
        if pairing["protocol"] != PROTOCOL["version"]:
            raise ValueError("Pairing belongs to a different protocol")
        report = freeze_sham(pairing, json.loads(args.calibration.read_text()), args.draw_seed)
        report["pairing_sha256"] = digest(args.pairing)
        report["calibration_sha256"] = digest(args.calibration)
    json_write(args.output, report)
    if report.get("status") == "no-go":
        raise SystemExit("Calibration feasibility failed; diagnostic only, no paired execution.")


if __name__ == "__main__":
    main()
