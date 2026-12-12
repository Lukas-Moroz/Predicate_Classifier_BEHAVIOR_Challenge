"""Exhaustively inspect the serialized state matrices of a small, explicit list of episodes."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

import fsspec
import h5py
import numpy as np

from audit_alignment import open_range
from enrich_inventory import EVIDENCE, RAW, RAW_REV, annotation_record, records
from presence_check import AG_MAGIC, omnigibson_uuid, valid_block


def audit(source, marker, annotation):
    name = marker["replayed_group"]
    with h5py.File(source, "r") as h:
        group = h["data"][name]
        states = group["state"]
        sizes = group["state_size"][()]
        if len(states) != len(sizes) or any(size < 0 or size > states.shape[1] for size in sizes):
            raise ValueError("State sizes disagree with the state matrix")
        scene = json.loads(h["data"].attrs["scene_file"])
        objects = defaultdict(set)
        for object_name, info in scene["objects_info"]["init_info"].items():
            fixed = info.get("args", {}).get("fixed_base")
            objects[omnigibson_uuid(object_name)].add((object_name, fixed))
        transitions = json.loads(group.attrs.get("transitions", "{}"))
        for transition in transitions.values():
            for entry in transition.get("objects", {}).get("add", []):
                args = entry.get("args") or {}
                if args.get("name"):
                    objects[omnigibson_uuid(args["name"])].add((args["name"], args.get("fixed_base")))
        arms = defaultdict(dict)
        invalid = 0
        duplicates = 0
        step = 256
        for start in range(0, len(states), step):
            window = states[start:start + step]
            for row, col in zip(*np.nonzero(window == AG_MAGIC)):
                frame = start + int(row)
                if col >= sizes[frame]:
                    continue
                block = valid_block(window[row], col, int(sizes[frame]))
                if block is None:
                    invalid += 1
                else:
                    arm, *payload = block
                    duplicates += frame in arms[arm]
                    arms[arm][frame] = tuple(payload)
        segments = []
        for arm, frames in sorted(arms.items()):
            for frame, payload in sorted(frames.items()):
                if frame - 1 in frames and payload == frames[frame - 1]:
                    segments[-1]["raw_state_end_exclusive"] = frame + 1
                    continue
                uuid, link, joint = payload
                matches = objects[uuid]
                object_name, fixed = next(iter(matches)) if len(matches) == 1 else (None, None)
                segments.append({
                    "arm": arm, "raw_state_start": frame, "raw_state_end_exclusive": frame + 1,
                    "object_uuid": uuid, "object_name": object_name, "link_index": link,
                    "joint": "SphericalJoint" if joint else "FixedJoint",
                    "mechanism": "articulated_or_fixed_target" if joint or fixed is True else (
                        "movable_fixed_target" if object_name and fixed is False else "unresolved_target"
                    ),
                })
        annotation_skills = annotation.get("segments") or []
        # Retain shared object identity as evidence while leaving comparison in the original two frame domains.
        for segment in segments:
            segment["related_annotation_skills"] = [
                {"descriptions": skill.get("skill_description"), "annotation_frame_duration": skill.get("frame_duration")}
                for skill in annotation_skills
                if segment["object_name"] in (skill.get("manipulating_object_id") or [])
                or any(segment["object_name"] in args for args in skill.get("object_id", []))
            ] if segment["object_name"] else []
        return {
            "path": marker["path"], "replayed_group": name,
            "state_rows_scanned": len(states),
            "states_with_marker": len(set().union(*arms.values())),
            "invalid_sentinels": invalid, "duplicate_arm_markers": duplicates,
            "object_phase_counts": dict(Counter(item["mechanism"] for item in segments)),
            "grasp_segments": segments,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    markers = records(EVIDENCE / "enriched_markers.jsonl")
    annotations = records(EVIDENCE / "enriched_annotations.jsonl")
    fs = fsspec.filesystem("http", headers={"User-Agent": "dataset-inventory-script"})
    output = EVIDENCE / "marker_frame_spot_checks.jsonl"
    completed = {path for path, row in records(output).items() if "error" not in row}
    with output.open("a", buffering=1) as out:
        for path in args.paths:
            if path in completed:
                continue
            ann_path = f"annotations/{Path(path).with_suffix('.json')}"
            try:
                annotation = annotations.get(ann_path) or annotation_record((ann_path, None))
                with open_range(fs, RAW, RAW_REV, path) as source:
                    row = audit(source, markers[path], annotation)
                row["annotation_valid_duration"] = annotation.get("valid_duration")
                row["annotation_task_duration"] = annotation.get("task_duration")
            except Exception as exc:
                row = {"path": path, "error": type(exc).__name__, "http_status": getattr(exc, "code", None)}
            out.write(json.dumps(row) + "\n")
            print(json.dumps({key: value for key, value in row.items() if key != "grasp_segments"}), flush=True)


if __name__ == "__main__":
    main()
