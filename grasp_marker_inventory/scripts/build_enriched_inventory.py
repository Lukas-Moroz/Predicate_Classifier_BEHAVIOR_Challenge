"""Build validated outputs from the enriched 2026 inventories."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import tempfile

from enrich_inventory import ANN_REV, RAW_REV, EVIDENCE, expected, records
from presence_check import omnigibson_uuid

PICKUP = {"pick up from"}
PLACEMENT = {
    "place in", "place in next to", "place on", "place on next to", "place under", "insert", "hang",
    "attach", "release", "hand over",
}
ARTICULATION = {"open door", "open drawer", "open lid", "close door", "close drawer", "close lid"}
PHASES = {"pickup": PICKUP, "placement": PLACEMENT, "articulation": ARTICULATION}
PREDICATE_SKILLS = {
    "grasped": PICKUP,
    "inside": {"place in", "place in next to", "insert"},
    "ontop": {"place on", "place on next to"},
    "nextto": {"place on next to", "place in next to"},
    "open": ARTICULATION,
}
MARKER_STATES = {
    "marker_present": "sampled_marker_present",
    "no_close_command": "command_only_inconclusive",
    "no_marker_probed": "sampled_miss_inconclusive",
}
FULL_HASH = re.compile(r"[0-9a-fA-F]{40}")
INSTANCE_SUFFIX = re.compile(r"(?:_[a-z]{6})?_\d+$")


def task(path):
    return int(path.split("/")[-2].split("-")[-1])


def listing(repo):
    files = {}
    for filename in sorted((EVIDENCE / "hf_listings" / repo).glob("task-*.json")):
        for item in json.loads(filename.read_text()):
            if item["type"] != "file" or not item["path"].endswith(".hdf5"):
                continue
            if item["path"] in files:
                raise ValueError(f'Duplicate listing path {item["path"]}')
            files[item["path"]] = item
    return files


def exact_hash(marker):
    raw = marker.get("og_recording_git_hash")
    scene = (marker.get("og_scene_version_metadata") or {}).get("git_hash")
    hashes = {value.lower() for value in (raw, scene) if isinstance(value, str) and FULL_HASH.fullmatch(value)}
    if len(hashes) > 1:
        return None, "conflict"
    if not hashes:
        return None, "unavailable"
    return hashes.pop(), "hdf5_attr" if isinstance(raw, str) and FULL_HASH.fullmatch(raw) else "scene_metadata"


def difference(a, b):
    return a - b if isinstance(a, int) and isinstance(b, int) else None


def valid_span(span):
    return (
        isinstance(span, list) and len(span) == 2 and
        all(type(index) is int for index in span) and 0 <= span[0] <= span[1]
    )


def frame_intervals(value):
    if isinstance(value, list) and value and all(isinstance(interval, list) for interval in value):
        return value
    return [value]


def marker_status(marker, group):
    if "error" in marker:
        return "read_error"
    if not marker:
        return "unprobed"
    return MARKER_STATES.get(group.get("status"), "unsupported_group_inconclusive")


def phase(arg, skill, frame_span, span_index, exact_names, category_candidates):
    return {
        "annotation_path": arg, "skill_index": skill.get("skill_idx"), "frame_span_index": span_index,
        "frame_span_valid": valid_span(frame_span),
        "frame_start": frame_span[0] if valid_span(frame_span) else None,
        "frame_end": frame_span[1] if valid_span(frame_span) else None,
        "skill_ids": skill.get("skill_id"), "descriptions": skill.get("skill_description"),
        "object_arguments": skill.get("object_id"), "manipulating_objects": skill.get("manipulating_object_id"),
        "skill_types": skill.get("skill_type"), "raw_segment": skill,
        "object_arguments_found_in_raw_registry": sorted(exact_names),
        "object_argument_name_prefix_candidates": category_candidates,
    }


def flatten_names(values):
    if isinstance(values, str):
        yield values
    elif isinstance(values, list):
        for value in values:
            yield from flatten_names(value)


def carry_candidates(segments, scene_names):
    """Pair named pickups and placements, exposing the identity granularity of the pair."""
    intervals = []
    active = {}
    ordered = sorted(
        (
            (span, skill) for skill in segments
            for span in frame_intervals(skill.get("frame_duration")) if valid_span(span)
        ),
        key=lambda item: item[0][0],
    )
    for (start, end), skill in ordered:
        descriptions = skill.get("skill_description") or []
        objects = skill.get("manipulating_object_id") or []
        if len(descriptions) != len(objects):
            continue
        for description, obj in zip(descriptions, objects):
            if not isinstance(obj, str) or not obj:
                continue
            if description in PICKUP:
                active[obj] = (start, end)
            elif description in PLACEMENT and obj in active:
                pickup_start, pickup_end = active.pop(obj)
                if pickup_end <= end:
                    intervals.append((pickup_start, end, obj, obj in scene_names))
    return intervals


def episode(path, entry, is_reused, marker, annotation, published, full_scan, action_check, skill_out):
    replay_group = marker.get("replayed_group")
    group = (marker.get("groups") or {}).get(replay_group, {})
    states = group.get("frames")
    actions = group.get("action_rows")
    pub_frames = published.get("length")
    duration = annotation.get("task_duration")
    valid = annotation.get("valid_duration")
    segments = annotation.get("segments")
    registry_available = "scene_object_names" in marker
    registry = set(marker.get("scene_object_names", [])) | set(group.get("transition_object_names", []))
    by_name_prefix = defaultdict(list)
    for name in sorted(registry):
        prefix = INSTANCE_SUFFIX.sub("", name)
        if prefix != name:
            by_name_prefix[prefix].append(name)
    identities = Counter()
    boundaries = []
    multi_interval_segments = 0
    if isinstance(segments, list):
        for skill in segments:
            related_objects = set(flatten_names(skill.get("object_id"))) | set(flatten_names(skill.get("manipulating_object_id")))
            exact_names = registry & related_objects
            prefix_candidates = {arg: by_name_prefix[arg] for arg in sorted(related_objects - exact_names)
                                 if arg in by_name_prefix}
            if registry_available:
                identities["exact"] += len(exact_names)
                identities["unique_prefix_candidate"] += sum(len(names) == 1 for names in prefix_candidates.values())
                identities["ambiguous_prefix_candidates"] += sum(len(names) > 1 for names in prefix_candidates.values())
                identities["unresolved"] += len(related_objects) - len(exact_names) - len(prefix_candidates)
            spans = frame_intervals(skill.get("frame_duration"))
            multi_interval_segments += len(spans) > 1
            for span_index, interval in enumerate(spans):
                item = phase(annotation["path"], skill, interval, span_index, exact_names, prefix_candidates)
                item["raw_path"] = path
                skill_out.write(json.dumps(item, separators=(",", ":")) + "\n")
            boundaries.extend(spans)
    valid_boundaries = [span for span in boundaries if valid_span(span)]
    low = min((span[0] for span in valid_boundaries), default=None)
    high = max((span[1] for span in valid_boundaries), default=None)
    counts = annotation.get("skill_counts")
    carries = carry_candidates(segments, registry) if segments is not None else None
    status = marker_status(marker, group)
    commit, commit_source = exact_hash(marker)
    audited_frames = full_scan.get("state_rows_scanned")
    audited_positive = full_scan.get("states_with_marker", 0)
    if audited_frames == states and audited_frames is not None:
        if audited_positive:
            status = "fully_scanned_marker_present"
        elif full_scan.get("invalid_sentinels"):
            status = "fully_scanned_candidate_unresolved"
        else:
            status = "fully_scanned_marker_absent"
    hit_object = group.get("hit_object")
    unique_hit = False
    if hit_object and hit_object in registry:
        uuid = omnigibson_uuid(hit_object)
        unique_hit = sum(omnigibson_uuid(name) == uuid for name in registry) == 1
    if hit_object and not registry_available:
        unique_hit = False
    action_zero = (action_check.get("action_offset_trials") or {}).get("0", {})
    actions_match = bool(action_zero.get("tested")) and action_zero["tested"] == action_zero["matches"]
    joint_trials = (action_check.get("proprioception_offset_trials") or {}).get("offset_scores") or {}
    joint_offset = min(joint_trials, key=lambda offset: joint_trials[offset]["held_out_rmse"]) if joint_trials else None
    if states is None or pub_frames is None or duration is None:
        alignment = "insufficient_metadata"
    elif valid_span(valid) and valid[1] > max(states, pub_frames):
        alignment = "valid_window_outside_both"
    elif states == pub_frames:
        alignment = "equal_raw_published_lengths"
    elif actions == pub_frames and states == actions + 1:
        alignment = "one_extra_raw_state"
    else:
        alignment = "other_raw_published_length_difference"
    row = {
        "path": path, "task_index": task(path), "cohort": "original_50" if task(path) < 50 else "new_50",
        "raw_sha256": entry["lfs"]["oid"], "raw_bytes": entry["size"], "identical_blob_in_2025": is_reused,
        "marker_status": status, "probe_source": group.get("probe_source"),
        "needs_full_marker_scan": status in {
            "sampled_miss_inconclusive", "command_only_inconclusive", "sampled_marker_present",
        },
        "sampled_marker_absence_needs_validation": status in {
            "sampled_miss_inconclusive", "command_only_inconclusive", "unsupported_group_inconclusive",
        },
        "marker_positive_object_identified": (
            unique_hit or any(s.get("object_name") for s in full_scan.get("grasp_segments", []))
        ),
        "fully_scanned_raw_state_rows": audited_frames,
        "fully_scanned_states_with_marker": full_scan.get("states_with_marker"),
        "fully_scanned_grasp_segments": len(full_scan["grasp_segments"]) if "grasp_segments" in full_scan else None,
        "detected_marker_in_other_demo_group": any(
            name != replay_group and evidence.get("status") == "marker_present"
            for name, evidence in (marker.get("groups") or {}).items()
        ),
        "sampled_marker_object": hit_object,
        "sampled_marker_frame": group.get("first_hit_frame"),
        "sampled_marker_arm": group.get("hit_arm"), "sampled_marker_joint": group.get("hit_joint"),
        "sampled_frames_examined": group.get("probes_used"),
        "marker_error": marker.get("error"),
        "og_version": marker.get("og_version"), "og_exact_git_hash": commit, "og_git_hash_source": commit_source,
        "og_hdf5_git_hash_raw": marker.get("og_recording_git_hash"),
        "og_scene_git_hash_raw": (marker.get("og_scene_version_metadata") or {}).get("git_hash"),
        "grasping_mode": json.dumps(marker.get("grasping_mode")) if marker else None,
        "replayed_group": replay_group, "raw_demo_group_count": len(marker.get("groups") or {}),
        "raw_state_rows": states, "raw_action_rows": actions, "raw_num_samples": group.get("num_samples"),
        "replayed_rollback_count": group.get("n_rollbacks"),
        "replayed_transition_count": len(group["transition_frames"]) if "transition_frames" in group else None,
        "published_episode_index": published.get("episode_index"), "published_frame_rows": pub_frames,
        "annotation_status": "read_error" if "error" in annotation else (
            "segments_available" if segments is not None else ("legacy_summary_only" if annotation else "unfetched")
        ),
        "annotation_error": annotation.get("error"),
        "annotation_task_duration": duration,
        "annotation_valid_start": valid[0] if valid_span(valid) else None,
        "annotation_valid_end": valid[1] if valid_span(valid) else None,
        "annotation_segments": len(segments) if segments is not None else None,
        "annotation_skill_entries": annotation.get("n_skills"),
        "annotation_earliest_boundary": low, "annotation_latest_boundary": high,
        "annotation_valid_frame_intervals": len(valid_boundaries) if segments is not None else None,
        "annotation_multi_interval_segments": multi_interval_segments if segments is not None else None,
        "annotation_invalid_boundaries": len(boundaries) - len(valid_boundaries) if segments is not None else None,
        "annotation_duration_minus_valid_width": difference(duration, valid[1] - valid[0] if valid_span(valid) else None),
        "annotation_end_minus_published_rows": difference(valid[1], pub_frames) if valid_span(valid) else None,
        "annotation_end_minus_raw_state_rows": difference(valid[1], states) if valid_span(valid) else None,
        "raw_state_minus_published_rows": difference(states, pub_frames),
        "raw_state_minus_action_rows": difference(states, actions),
        "alignment_length_evidence": alignment, "physical_state_alignment_verified": False,
        "raw_actions_match_published_at_tested_indices": actions_match if action_zero else None,
        "raw_state_best_offset_from_published_joint_index": int(joint_offset) if joint_offset is not None else None,
        "raw_state_best_joint_rmse": joint_trials[joint_offset]["held_out_rmse"] if joint_offset is not None else None,
        "annotation_carry_intervals": annotation.get("n_carries_closed"),
        "annotation_carry_frames": annotation.get("carry_frames"),
        "annotation_named_carry_intervals": len(carries) if carries is not None else None,
        "annotation_instance_named_carry_intervals": (
            sum(exact for _, _, _, exact in carries) if carries is not None and registry_available else None
        ),
        "annotation_named_carry_frames": sum(end - start for start, end, _, _ in carries) if carries is not None else None,
    }
    for status_name in ("exact", "unique_prefix_candidate", "ambiguous_prefix_candidates", "unresolved"):
        row[f"annotation_object_arguments_{status_name}"] = (
            identities[status_name] if registry_available and segments is not None else None
        )
    for name, skills in PHASES.items():
        row[f"annotation_{name}_skills"] = sum(counts.get(skill, 0) for skill in skills) if counts is not None else None
    for predicate, skills in PREDICATE_SKILLS.items():
        if predicate == "grasped":
            if row["marker_positive_object_identified"]:
                label = ("direct_assisted_grasp_positive_frames" if audited_positive
                         else "direct_assisted_grasp_positive_at_probed_frame")
            else:
                label = "inconclusive_requires_additional_evidence"
        elif states is None:
            label = "raw_object_state_unverified"
        elif predicate == "ontop":
            label = "candidate_requires_contact_enabled_replay"
        else:
            label = "candidate_requires_object_state_reconstruction"
        row[f"{predicate}_state_evidence"] = label
        row[f"{predicate}_annotation_proxy"] = any(counts.get(skill, 0) for skill in skills) if counts is not None else None
    return row


def counter(rows, key):
    return dict(Counter(str(row[key]) if row[key] is not None else "unknown" for row in rows))


def totals(rows):
    counts = {
        "demonstrations": len(rows),
        "marker_status": counter(rows, "marker_status"),
        "raw_actions_match_published_at_tested_indices": counter(rows, "raw_actions_match_published_at_tested_indices"),
        "raw_state_best_offset_from_published_joint_index": counter(rows, "raw_state_best_offset_from_published_joint_index"),
        "annotation_has_invalid_boundaries": sum(bool(row["annotation_invalid_boundaries"]) for row in rows),
        "annotation_valid_frame_intervals": sum(row["annotation_valid_frame_intervals"] or 0 for row in rows),
        "annotation_multi_interval_segments": sum(row["annotation_multi_interval_segments"] or 0 for row in rows),
        "annotation_status": counter(rows, "annotation_status"),
        "alignment_length_evidence": counter(rows, "alignment_length_evidence"),
        "raw_state_minus_action_rows": counter(rows, "raw_state_minus_action_rows"),
        "raw_state_minus_published_rows": counter(rows, "raw_state_minus_published_rows"),
        "annotation_end_minus_published_rows": counter(rows, "annotation_end_minus_published_rows"),
        "annotation_end_minus_raw_state_rows": counter(rows, "annotation_end_minus_raw_state_rows"),
        "annotation_duration_minus_valid_width": counter(rows, "annotation_duration_minus_valid_width"),
        "og_git_hash_source": counter(rows, "og_git_hash_source"),
        "published_frame_rows": sum(row["published_frame_rows"] or 0 for row in rows),
        "identical_blob_in_2025": sum(row["identical_blob_in_2025"] for row in rows),
        "identified_marker_positives": sum(row["marker_positive_object_identified"] for row in rows),
        "sampled_positive_joint_type": dict(Counter(
            row["sampled_marker_joint"] for row in rows if row["sampled_marker_joint"] is not None
        )),
        "markers_in_other_demo_groups": sum(row["detected_marker_in_other_demo_group"] for row in rows),
        "needs_full_marker_scan": sum(row["needs_full_marker_scan"] for row in rows),
        "sampled_marker_absence_needs_validation": sum(row["sampled_marker_absence_needs_validation"] for row in rows),
    }
    for measure in (
        "pickup_skills", "placement_skills", "articulation_skills", "carry_intervals", "carry_frames",
        "named_carry_intervals", "instance_named_carry_intervals", "named_carry_frames",
    ):
        values = [row[f"annotation_{measure}"] for row in rows if row[f"annotation_{measure}"] is not None]
        counts[f"annotation_{measure}"] = {
            "observed_demos": len(values), "nonzero_demos": sum(x > 0 for x in values), "sum": sum(values),
        }
    counts["annotation_object_arguments"] = {
        status: sum(row[f"annotation_object_arguments_{status}"] or 0 for row in rows)
        for status in ("exact", "unique_prefix_candidate", "ambiguous_prefix_candidates", "unresolved")
    }
    counts["annotation_object_argument_coverage_demos"] = sum(
        row["annotation_object_arguments_exact"] is not None for row in rows
    )
    counts["predicate_state_evidence"] = {
        name: counter(rows, f"{name}_state_evidence") for name in PREDICATE_SKILLS
    }
    counts["predicate_annotation_proxy"] = {
        name: counter(rows, f"{name}_annotation_proxy") for name in PREDICATE_SKILLS
    }
    return counts


def task_columns(counts):
    marker = counts["marker_status"]
    annotation = counts["annotation_status"]
    return {
        "n_marker_positive": marker.get("sampled_marker_present", 0) + marker.get("fully_scanned_marker_present", 0),
        "n_marker_absent_full_scan": marker.get("fully_scanned_marker_absent", 0),
        "n_inconclusive_sampled_miss": marker.get("sampled_miss_inconclusive", 0),
        "n_annotations_with_segments": annotation.get("segments_available", 0),
        "n_demos_with_pickup_annotations": counts["annotation_pickup_skills"]["nonzero_demos"],
        "n_demos_with_carry_candidates": counts["annotation_named_carry_intervals"]["nonzero_demos"],
        "n_demos_with_placement_annotations": counts["annotation_placement_skills"]["nonzero_demos"],
        "n_demos_with_articulation_annotations": counts["annotation_articulation_skills"]["nonzero_demos"],
    }


def write_csv(path, rows):
    with open(path, "w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=sorted({key for row in rows for key in row}))
        writer.writeheader()
        writer.writerows(rows)


def write_findings(output, report):
    overall = report["all"]
    heading = "Inventory progress snapshot" if report["partial"] else "Validated inventory results"
    lines = [f"# {heading}", "",
             "| Evidence | All | Original 50 | New 50 |", "| --- | ---: | ---: | ---: |"]
    columns = [report[group] for group in ("all", "original_50", "new_50")]

    def add(label, value):
        lines.append("| " + " | ".join([label, *(f"{value(group):,}" for group in columns)]) + " |")

    add("Manifest episodes", lambda group: group["demonstrations"])
    for name, label in (
        ("sampled_marker_present", "Sampled marker positives"),
        ("fully_scanned_marker_present", "Full-scan marker positives"),
        ("fully_scanned_marker_absent", "Full-scan marker absences"),
        ("sampled_miss_inconclusive", "Inconclusive sampled misses"),
        ("command_only_inconclusive", "No close command, grasp state inconclusive"),
        ("unsupported_group_inconclusive", "Unsupported raw trajectory layouts"),
        ("unprobed", "Raw trajectories pending"),
        ("read_error", "Raw trajectories with pending read errors"),
    ):
        add(label, lambda group: group["marker_status"].get(name, 0))
    add("Identified assisted-marker positives", lambda group: group["identified_marker_positives"])
    add("Recording SHA in HDF5 attribute", lambda group: group["og_git_hash_source"].get("hdf5_attr", 0))
    add("Recording SHA in scene metadata", lambda group: group["og_git_hash_source"].get("scene_metadata", 0))
    add("Full annotations with segment fields", lambda group: group["annotation_status"].get("segments_available", 0))
    add("Valid annotation frame intervals", lambda group: group["annotation_valid_frame_intervals"])
    for name, label in (
        ("pickup_skills", "Annotated pickup skills"),
        ("placement_skills", "Annotated placement skills"),
        ("articulation_skills", "Annotated articulation skills"),
        ("named_carry_intervals", "Carry candidates with matching annotation names"),
        ("instance_named_carry_intervals", "Carry candidates with an exact instance name"),
    ):
        add(label, lambda group: group[f"annotation_{name}"]["sum"])
    add("Raw and published lengths equal", lambda group: group["raw_state_minus_published_rows"].get("0", 0))
    add("One extra raw state row", lambda group: group["raw_state_minus_published_rows"].get("1", 0))
    add("Annotation end equals published length", lambda group: group["annotation_end_minus_published_rows"].get("0", 0))
    add("Raw and published actions matched in spot check", lambda group: group["raw_actions_match_published_at_tested_indices"].get("True", 0))
    lines.extend([
        "", f'The cache contains {overall["published_frame_rows"]:,} published frame rows across matched metadata.',
        "Marker absences refer to the serialized block in inspected rows.",
        "Duration comparisons and action checks leave physical-event synchronization open.",
        "Skill statistics describe annotation coverage and intent.",
        "", "See the per-demo CSV and exact-version table for the underlying evidence.",
    ])
    (output / "inventory_results.md").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    raw = listing("behavior-1k__2026-challenge-rawdata")
    raw_manifest = expected("markers")
    ann_manifest = expected("annotations")
    annotations_to_raw = {path: path.removeprefix("annotations/").removesuffix(".json") + ".hdf5" for path in ann_manifest}
    if (
        len(raw_manifest) != 20000 or len(raw) != 20000 or set(raw_manifest) != raw.keys() or
        len(ann_manifest) != 20000 or set(annotations_to_raw.values()) != raw.keys() or
        Counter(map(task, raw)) != {i: 200 for i in range(100)}
    ):
        raise ValueError("Raw and annotation manifests do not form the expected 100 tasks of 200 recordings")
    raw_to_ann = {value: key for key, value in annotations_to_raw.items()}
    markers = records(EVIDENCE / "enriched_markers.jsonl")
    ann = records(EVIDENCE / "enriched_annotations.jsonl")
    pub = EVIDENCE / "published_episodes.jsonl"
    published = {}
    published_indices = set()
    if pub.exists():
        for row in map(json.loads, pub.read_text().splitlines()):
            apath = row["annotation_path"]
            if apath in published or apath not in annotations_to_raw:
                raise ValueError(f"Unexpected or duplicate published episode {apath}")
            raw_path = annotations_to_raw[apath]
            if row["task_index"] != task(raw_path) or int(row["raw_episode_id"]) != int(Path(raw_path).stem.split("_")[-1]):
                raise ValueError(f"Published episode identifier disagrees with manifest for {apath}")
            index = row["episode_index"]
            if (index in published_indices or row["length"] <= 0 or
                    row["dataset_to_index"] - row["dataset_from_index"] != row["length"]):
                raise ValueError(f"Invalid published index or frame count for {apath}")
            published_indices.add(index)
            published[apath] = row
        if published_indices != set(range(len(published_indices))):
            raise ValueError("Published episode indices are not contiguous")
    for rows, wanted, revision in ((markers, raw, RAW_REV), (ann, annotations_to_raw, ANN_REV)):
        if rows.keys() - wanted.keys() or any(row.get("revision") != revision for row in rows.values() if "error" not in row):
            raise ValueError("Unexpected checkpoint paths or revision")
    missing = {
        "marker_without_success": len(raw) - sum("error" not in row for row in markers.values()),
        "annotations_without_success": len(raw) - sum("error" not in row for row in ann.values()),
        "missing_published_metadata": len(raw) - len(published),
    }
    if not args.partial and any(missing.values()):
        raise SystemExit(f"Final inventory blocked by completeness checks: {missing}")
    if args.partial:
        for kind, rows, legacy_name in (
            ("markers", markers, "presence_check_2026_rawdata.jsonl"),
            ("annotations", ann, "annotation_summaries_2026_demos.jsonl"),
        ):
            for path, row in records(EVIDENCE / legacy_name).items():
                if "error" not in row and (path not in rows or "error" in rows[path]):
                    rows[path] = row
    full_scans = records(EVIDENCE / "marker_frame_spot_checks.jsonl")
    action_checks = records(EVIDENCE / "alignment_action_spot_checks.jsonl")
    older = {entry["lfs"]["oid"] for entry in listing("behavior-1k__2025-challenge-rawdata").values()}
    destination = EVIDENCE / ("inventory_in_progress" if args.partial else "validated_inventory")
    if args.partial:
        destination.mkdir(exist_ok=True)
        output = destination
    else:
        output = Path(tempfile.mkdtemp(prefix="inventory_validating_", dir=EVIDENCE))
        output.chmod(0o750)
    with (output / "skill_segments.jsonl").open("w") as skill_out:
        episodes = [
            episode(
                path, raw[path], raw[path]["lfs"]["oid"] in older, markers.get(path, {}),
                ann.get(raw_to_ann[path], {}), published.get(raw_to_ann[path], {}),
                full_scans.get(path, {}), action_checks.get(path, {}), skill_out,
            )
            for path in sorted(raw)
        ]
    tasks = defaultdict(list)
    cohorts = defaultdict(list)
    task_names = {}
    task_metadata = Path("/mnt/lustre/koa/scratch/lmoroz/og/data/2026-challenge-task-instances/metadata/task.jsonl")
    if task_metadata.exists():
        task_names = {row["task_index"]: row["task_name"] for row in map(json.loads, task_metadata.read_text().splitlines())}
    goal_predicates = defaultdict(set)
    goal_file = EVIDENCE.parents[1] / "predicate_implementation_audit/evidence/goal_atoms_four_predicates.csv"
    if goal_file.exists():
        with goal_file.open() as source:
            for atom in csv.DictReader(source):
                goal_predicates[atom["task_id"]].add(atom["predicate"])
    versions = defaultdict(list)
    for row in episodes:
        row["task_name"] = task_names.get(row["task_index"])
        for predicate in ("inside", "ontop", "nextto", "open"):
            row[f"task_goal_includes_{predicate}"] = (
                predicate in goal_predicates[row["task_name"]] if row["task_name"] in goal_predicates else None
            )
        tasks[row["task_index"]].append(row)
        cohorts[row["cohort"]].append(row)
        versions[row["og_version"], row["og_exact_git_hash"], row["og_git_hash_source"]].append(row)
    task_rows = []
    for task_index, rows in sorted(tasks.items()):
        t = totals(rows)
        task_rows.append({
            "task_index": task_index, "task_name": task_names.get(task_index), "cohort": rows[0]["cohort"],
            **task_columns(t),
            **{key: json.dumps(value, sort_keys=True) if isinstance(value, dict) else value for key, value in t.items()},
        })
    version_rows = []
    for (version, commit, source), rows in sorted(versions.items(), key=lambda pair: str(pair[0])):
        for cohort in ("original_50", "new_50"):
            subset = [row for row in rows if row["cohort"] == cohort]
            if not subset:
                continue
            status_counts = counter(subset, "marker_status")
            version_rows.append({
                "og_version": version, "og_exact_git_hash": commit, "og_git_hash_source": source, "cohort": cohort,
                "demonstrations": len(subset),
                "marker_present": status_counts.get("sampled_marker_present", 0) + status_counts.get("fully_scanned_marker_present", 0),
                "marker_absent_full_scan": status_counts.get("fully_scanned_marker_absent", 0),
                "sampled_miss_inconclusive": status_counts.get("sampled_miss_inconclusive", 0),
                **status_counts,
            })
    write_csv(output / "per_demo_inventory.csv", episodes)
    write_csv(output / "per_task_inventory.csv", task_rows)
    write_csv(output / "marker_by_recording_version.csv", version_rows)
    report = {
        "partial": args.partial, "completeness": missing, "all": totals(episodes),
        **{name: totals(rows) for name, rows in cohorts.items()},
    }
    (output / "overall_statistics.json").write_text(json.dumps(report, indent=2) + "\n")
    write_findings(output, report)
    if not args.partial:
        if destination.exists():
            for artifact in output.iterdir():
                artifact.replace(destination / artifact.name)
            output.rmdir()
        else:
            output.rename(destination)
    print(json.dumps(missing))


if __name__ == "__main__":
    main()
