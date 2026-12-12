"""Read pinned challenge episodes and decode selected unary states without simulator replay."""
import json
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
VERIFIER = HERE.parent
ROOTS = [VERIFIER / "data", VERIFIER / "data_relational", HERE]
sys.path.insert(0, str(VERIFIER / "data" / "scripts"))
from common import VKEY  # noqa: E402
from extract_states import euler_chain, mat2quat, quat2mat, uuid  # noqa: E402

TARGETS = {
    0: ("radio_receiver.n.01_1", "radio", "the radio is turned on"),
    70: ("microwave.n.02_1", "microwave", "the microwave is turned on"),
    77: ("modem.n.01_1", "modem", "the modem is turned on"),
    89: ("facsimile.n.02_1", "fax machine", "the fax machine is turned on"),
}
SIZES = {"ToggledOn": 2, "Temperature": 1, "MaxTemperature": 1}
EXTR = "observation.robot2cam_pose.zed_link_camera_0"


def local(group, file):
    for root in ROOTS:
        path = root / "raw" / group / file
        if path.is_file() and path.stat().st_size:
            return path
    raise FileNotFoundError(file)


def episodes(task, count):
    chunk = f"chunk-{task:03d}"
    index = pd.read_parquet(local("demos", f"meta/episodes/{chunk}/file-000.parquet"))
    return index.sort_values("episode_index").head(count).to_dict("records")


def raw_path(task, episode):
    return local("rawdata", f"task-{task:04d}/episode_{episode['raw_episode_id']:08d}.hdf5")


def media(task, episode):
    chunk = f"chunk-{task:03d}"
    data = local("demos", f"data/{chunk}/file-{episode['data/file_index']:03d}.parquet")
    video = local("demos", f"{VKEY}/{chunk}/file-{episode[f'{VKEY}/file_index']:03d}.mp4")
    timestamp = episode[f"{VKEY}/from_timestamp"]
    return data, video, int(round(timestamp * 30))


def cameras(data, episode):
    frame_data = pd.read_parquet(data, columns=["frame_index", EXTR],
                                 filters=[("episode_index", "=", episode["episode_index"])])
    frame_data = frame_data.sort_values("frame_index")
    np.testing.assert_array_equal(frame_data.frame_index, np.arange(episode["length"]))
    return np.stack(frame_data[EXTR]).astype(np.float64)


def annotation(episode):
    return json.loads(local("demos", episode["annotation_path"]).read_text())


def phases(ann, length):
    result = np.full(length, "", dtype=object)
    for skill in ann["skill_annotation"]:
        span = skill["frame_duration"]
        for lo, hi in span if isinstance(span[0], list) else [span]:
            result[lo:hi] = "|".join(skill["skill_description"])
    return result


def body_at(row, pos, size):
    return (pos + 1 + size <= len(row) and row[pos + 1] in (0, 1)
            and np.isfinite(row[pos + 2:pos + 15]).all()
            and abs(np.linalg.norm(row[pos + 5:pos + 9]) - 1) < 1e-3)


def layout(initial):
    """Rigid root (14 floats), joint pos/vel, then state slots in recorded JSON order."""
    start = 14 + 2 * len(initial.get("joint_pos", ()))
    slices = {}
    for state in initial.get("non_kin", {}):
        end = start + SIZES[state]
        slices[state] = slice(start, end)
        start = end
    return slices, start


def read_states(path, instances=None):
    """Validate UUID hits, tuple values and entry boundaries. Carry only through absent entries."""
    with h5py.File(path) as h5:
        data = h5["data"]
        scene = json.loads(data.attrs["scene_file"])
        registry = scene["state"]["registry"]["object_registry"]
        objects = scene["objects_info"]["init_info"]
        uid = {name: np.float32(uuid(name)) for name in registry}
        assert len(set(uid.values())) == len(uid), path
        known = set(uid.values())
        scope = scene["metadata"]["task"]["inst_to_name"]
        robot = scope["agent.n.01_1"]
        assert objects[robot]["class_name"] == "R1Pro" or objects[robot]["args"].get("model") == "r1pro", (path, robot)
        if instances is None:
            instances = [instance for instance, name in scope.items()
                         if set(registry.get(name, {}).get("non_kin", {})) & SIZES.keys()
                         and set(registry[name]["non_kin"]) <= SIZES.keys()]
        group = max((key for key in data if key.startswith("demo_")), key=lambda key: int(key[5:]))
        demo = data[group]
        states = demo["state"]
        sizes = demo["state_size"][()]
        base = np.empty((len(states), 7), dtype=np.float64)
        targets = {}
        for instance in instances:
            name = scope[instance]
            fields, width = layout(registry[name])
            targets[name] = {
                "instance": instance, "fields": fields, "width": width,
                "initial": registry[name]["non_kin"], "asset": objects[name]["args"],
                "pose": np.full((len(states), 7), np.nan),
                "values": {field: np.full((len(states), SIZES[field]), np.nan) for field in fields},
                "source_row": np.full(len(states), -1), "ambiguous": [],
                "rejected_hits": 0, "terminal_entry_count": 0,
            }
        tracked = {uid[name]: name for name in [robot, *targets]}
        for start in range(0, len(states), 256):
            block = states[start:start + 256]
            hits = np.nonzero(np.isin(block, list(tracked)))
            by_row = {}
            for row_idx, col in zip(*hits):
                t = start + row_idx
                if col < sizes[t]:
                    by_row.setdefault((row_idx, tracked[block[row_idx, col]]), []).append(col)
            for row_idx, raw in enumerate(block):
                t = start + row_idx
                row = raw[:sizes[t]]
                locations = [i for i in by_row.get((row_idx, robot), ()) if body_at(row, i, 20)]
                assert len(locations) == 1, (path, t, robot, locations)
                i = locations[0]
                root_rotation = quat2mat(row[i + 5:i + 9].astype(np.float64))
                x, y, z, rx, ry, rz = row[i + 15:i + 21].astype(np.float64)
                base[t, :3] = row[i + 2:i + 5] + root_rotation @ [x, y, z]
                base[t, 3:] = mat2quat(root_rotation @ euler_chain(rx, ry, rz))
                for name, target in targets.items():
                    locations = by_row.get((row_idx, name), ())
                    candidates = [i for i in locations if body_at(row, i, target["width"])]
                    valid = []
                    for i in candidates:
                        end = i + 1 + target["width"]
                        if end != len(row) and (row[end] not in known or not body_at(row, end, 14)):
                            continue
                        values = {field: row[i + 1:end][span] for field, span in target["fields"].items()}
                        if not all(np.isfinite(value).all() for value in values.values()):
                            continue
                        if "ToggledOn" in values:
                            bit, steps = values["ToggledOn"]
                            if bit not in (0, 1) or not 0 <= steps == int(steps):
                                continue
                        valid.append((i, values, end == len(row)))
                    target["rejected_hits"] += len(locations) - len(valid)
                    if len(valid) == 1:
                        i, values, terminal = valid[0]
                        target["pose"][t] = row[i + 2:i + 9]
                        target["source_row"][t] = t
                        target["terminal_entry_count"] += terminal
                        for field, val in values.items():
                            target["values"][field][t] = val
                    elif candidates:
                        target["ambiguous"].append(t)
                    elif t:
                        target["source_row"][t] = target["source_row"][t - 1]
        for target in targets.values():
            source = target["source_row"]
            mask = source >= 0
            target["pose"][mask] = target["pose"][source[mask]]
            for val in target["values"].values():
                val[mask] = val[source[mask]]
        details = {
            "path": str(path), "versions": scene["versions"], "demo_group": group,
            "scene": scene["init_info"]["args"]["scene_model"], "outcome": demo.attrs.get("completion_reason"),
        }
    return base, targets, details


def known_changes(values):
    return np.flatnonzero(np.isfinite(values[:-1]) & np.isfinite(values[1:]) &
                          (values[:-1] != values[1:])) + 1
