"""Record OmniGibson 3.9.2 task-pair values around each contact-enabled playback step.

DERIVED FROM replay_relations.py (Task 67 only, left untouched) by Claude, 2026-12-01: the pair list and the challenge task
name come from TASK_SPECS and --task. Logic otherwise identical. GPU run UNTESTED for tasks 70/85; CPU --check tested."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import sys

import h5py

# Pairs per task: (predicate, scope instance A, scope instance B). nextto/touching/under are added for every ontop pair.
TASK_SPECS = {
    67: dict(name="boxing_food_after_dinner", pairs=(
        ("inside", "tupperware.n.01_1", "electric_refrigerator.n.01_1"),
        ("ontop", "plate.n.04_1", "sink.n.01_1"),
        ("ontop", "plate.n.04_2", "sink.n.01_1"),
    )),
    70: dict(name="thawing_frozen_food", pairs=(
        ("inside", "plate.n.04_1", "microwave.n.02_1"),
        ("inside", "plate.n.04_2", "microwave.n.02_1"),
        ("ontop", "chicken_breast.n.02_1", "plate.n.04_1"),
        ("ontop", "chicken_breast.n.02_1", "plate.n.04_2"),
    )),
    85: dict(name="putting_dirty_dishes_in_sink", pairs=tuple(
        (predicate, item, "sink.n.01_1")
        for predicate in ("inside", "ontop")
        for item in ("plate.n.04_1", "plate.n.04_2", "bowl.n.01_1", "bowl.n.01_2")
    )),
}
PAIR_INSTANCES = TASK_SPECS[67]["pairs"]  # default, as in replay_relations.py
ADDITIONAL_PREDICATES = ("nextto", "touching", "under")
VALUE_CALLBACKS = {"inside": ["before", "after"], **{
    name: ["after"] for name in ("ontop", *ADDITIONAL_PREDICATES)
}}
RESUME_OVERLAP_ROWS = 10


def read_plan(raw, pair_instances=PAIR_INSTANCES):
    with h5py.File(raw, "r") as recording:
        data = recording["data"]
        scene = json.loads(data.attrs["scene_file"])
        scopes = scene["metadata"]["task"]["inst_to_name"]
        names = [(predicate, scopes[a], scopes[b]) for predicate, a, b in pair_instances]
        additional_names = [
            (predicate, a, b)
            for kind, a, b in names
            if kind == "ontop"
            for predicate in ADDITIONAL_PREDICATES
        ]
        group = max((k for k in data if k.startswith("demo_")), key=lambda k: int(k.split("_")[1]))
        steps = len(data[group]["action"])
        for key in ("state", "state_size", "reward", "terminated", "truncated"):
            if len(data[group][key]) != steps:
                raise ValueError(f"{group}/{key} has a different length from action")
        if not steps:
            raise ValueError(f"{group} has no playback steps")
        init = scene["objects_info"]["init_info"]
        objects = {name: init[name]["args"] for _, a, b in names for name in (a, b)}
        return dict(raw=str(raw), group=group, steps=steps, names=names,
                    additional_names=additional_names, value_callbacks=VALUE_CALLBACKS,
                    recording_versions=scene["versions"], objects=objects)


def check_assets(plan, data_path):
    target_md5 = {}
    for name, a in plan["objects"].items():
        model = a["model"]
        asset = data_path / f"behavior-1k-assets/objects/{a['category']}/{model}/usd/{model}.encrypted.usd"
        target_md5[name] = hashlib.md5(asset.read_bytes()).hexdigest()
        if target_md5[name] != a["expected_file_hash"]:
            raise RuntimeError(f"Recording geometry mismatch for {name}: {target_md5[name]}")
    return target_md5


def read_prefix(path, plan, raw_sha256, legacy_sha256):
    """Read the contiguous prefix of complete before/after pairs from a stopped attempt."""
    with path.open() as stream:
        header = json.loads(stream.readline())
        if header.get("raw_sha256", legacy_sha256) != raw_sha256:
            raise ValueError(f"Resume recording SHA-256 mismatch in {path}")
        expected = json.loads(json.dumps(plan))
        for key in ("group", "steps", "names", "recording_versions", "objects"):
            if header.get(key) != expected[key]:
                raise ValueError(f"Resume plan mismatch for {key} in {path}")
        if header.get("evaluator") != "3.9.2" or header.get("include_contacts") is not True:
            raise ValueError(f"Resume prefix did not use the required contact evaluator: {path}")
        if header.get("include_robot_control") is not False:
            raise ValueError(f"Resume prefix did not disable robot control: {path}")
        if "additional_names" in header:
            for key in ("additional_names", "value_callbacks"):
                if header.get(key) != expected[key]:
                    raise ValueError(f"Resume plan mismatch for {key} in {path}")
            additional_names = plan["additional_names"]
        else:
            additional_names = []
        records = []
        for line in stream:
            # A crash can leave a partial final line or a before-step record only.
            if not line.endswith("\n"):
                break
            record = json.loads(line)
            row, after_step = divmod(len(records), 2)
            if (row >= plan["steps"] or record.get("raw_row") != row
                    or record.get("after_step") is not bool(after_step)):
                raise ValueError(f"Non-contiguous replay record at row {row} in {path}")
            pairs = [(value["predicate"], *value["args"]) for value in record["values"]]
            expected_pairs = plan["names"] + (additional_names if after_step else [])
            if pairs != expected_pairs:
                raise ValueError(f"Unexpected predicate pairs at row {row} in {path}")
            for value in record["values"]:
                required = {"predicate", "args"}
                if value["predicate"] == "inside" or after_step:
                    required.add("value")
                if value["predicate"] == "ontop" and after_step:
                    required.add("touching")
                if value.keys() != required or any(
                    type(value[key]) is not bool for key in required - {"predicate", "args"}
                ):
                    raise ValueError(f"Invalid predicate values at row {row} in {path}")
            if after_step and additional_names:
                contacts = {tuple(obj["args"]): obj["touching"] for obj in record["values"]
                            if obj["predicate"] == "ontop"}
                for obj in record["values"]:
                    if obj["predicate"] == "touching" and obj["value"] != contacts[tuple(obj["args"])]:
                        raise ValueError(f"Inconsistent touching values at row {row} in {path}")
            records.append(record)
    return header, records[:len(records) // 2 * 2]


@contextmanager
def suppress_callback_render(sim, is_redundant):
    """Keep lifecycle renders, suppress the one explicit render after each replay callback."""
    render = sim.render

    def render_if_needed():
        if not is_redundant():
            render()

    sim.render = render_if_needed
    try:
        yield
    finally:
        del sim.render


def replay(raw, out, plan, raw_sha256, prefix_header, prefix, resume_source, task):
    import omnigibson as og
    from omnigibson.envs import HDF5PlaybackWrapper
    from omnigibson.macros import gm
    from omnigibson.object_states import Inside, NextTo, OnTop, Touching, Under

    if og.__version__ != "3.9.2":
        raise RuntimeError(f"Expected OmniGibson 3.9.2, got {og.__version__}")
    og_root = Path(og.__file__).resolve().parents[1]
    sys.path.insert(0, str(og_root / "scripts/learning"))
    from replay_obs import _find_full_scene_file, _load_challenge_available_tasks, _load_room_instances

    gm.ENABLE_TRANSITION_RULES = False
    gm.RENDER_VIEWER_CAMERA = False
    if gm.VISUAL_ONLY:
        raise RuntimeError("Contact replay requires active collision geometry")
    target_md5 = check_assets(plan, Path(gm.DATA_PATH))
    scene_model = _load_challenge_available_tasks()[task][0]["scene_model"]
    full_scene = _find_full_scene_file(task, scene_model)
    rooms = _load_room_instances(task)
    if prefix_header is not None:
        for key, value in (("full_scene", full_scene), ("rooms", rooms), ("target_asset_md5", target_md5)):
            if prefix_header.get(key) != value:
                raise ValueError(f"Resume evaluator context mismatch for {key}")
    env = HDF5PlaybackWrapper.create_from_hdf5(
        input_path=str(raw),
        output_path=str(out / "wrapper.hdf5"),
        overwrite=False,
        include_contacts=True,
        include_robot_control=False,
        include_task_obs=False,
        robot_obs_modalities=(),
        include_sensor_names=[],
        external_sensors_config=[],
        n_render_iterations=0,
        full_scene_file=full_scene,
        load_room_instances=rooms,
    )
    env.load_observation_space()
    call = 0
    suppress_next_render = False
    resume_row = len(prefix) // 2
    overlap_start = max(0, resume_row - RESUME_OVERLAP_ROWS)
    legacy_prefix = bool(prefix) and "additional_names" not in prefix_header
    backfilled_rows = resume_row if legacy_prefix else (prefix_header or {}).get("backfilled_additional_rows", 0)
    classes = {"inside": Inside, "ontop": OnTop, "nextto": NextTo, "touching": Touching, "under": Under}
    core_count = len(plan["names"])

    def state_value(predicate, a, b):
        obj_a, obj_b = [env.scene.object_registry("name", name) for name in (a, b)]
        return bool(obj_a.states[classes[predicate]].get_value(obj_b))

    def core_values(after_step):
        values = []
        for predicate, a, b in plan["names"]:
            result = dict(predicate=predicate, args=[a, b])
            if predicate == "inside" or after_step:
                result["value"] = state_value(predicate, a, b)
            if predicate == "ontop" and after_step:
                result["touching"] = state_value("touching", a, b)
            values.append(result)
        return values

    def additional_values(core):
        contacts = {tuple(obj["args"]): obj["touching"] for obj in core if obj["predicate"] == "ontop"}
        return [
            dict(predicate=predicate, args=[a, b],
                 value=contacts[a, b] if predicate == "touching" else state_value(predicate, a, b))
            for predicate, a, b in plan["additional_names"]
        ]
    pending = out / "relations.incomplete.jsonl"
    staging = out / "relations.prefix.staging.jsonl" if prefix else pending
    with staging.open("x", buffering=1) as stream:
        header = dict(plan, evaluator=og.__version__, evaluator_file=str(Path(og.__file__).resolve()),
                      full_scene=full_scene, rooms=rooms, include_contacts=True, include_robot_control=False,
                      target_asset_md5=target_md5, raw_sha256=raw_sha256, render_mode="physics_only_steps",
                      resume_source=resume_source, resume_row=resume_row, backfilled_additional_rows=backfilled_rows)
        stream.write(json.dumps(header) + "\n")

        def collect():
            nonlocal call, suppress_next_render
            # The first two callbacks are the initialization load/step. Each
            # subsequent pair brackets one playback step at raw row (call-2)//2.
            current = call
            call += 1
            if current < 2:
                return
            row, after_step = divmod(current - 2, 2)
            if row >= plan["steps"]:
                raise RuntimeError(f"Unexpected callback after final raw row {row - 1}")
            # The pinned wrapper renders immediately after this callback returns.
            suppress_next_render = bool(after_step)
            if row < overlap_start and (not legacy_prefix or not after_step):
                return

            idx = 2 * row + after_step
            saved = prefix[idx] if row < resume_row else None
            # Old attempts recorded touching alongside ontop. Preserve that
            # measurement, then backfill nextto/under from the after-step state.
            if row < overlap_start:
                values = saved["values"]
            else:
                values = core_values(after_step)
                if saved is not None and values != saved["values"][:core_count]:
                    raise RuntimeError(f"Resume overlap differs at raw row {row}, after_step={bool(after_step)}")
            if after_step:
                values = values + additional_values(values)
            record = dict(raw_row=row, after_step=bool(after_step), values=values)
            if saved is not None:
                if legacy_prefix:
                    prefix[idx] = record
                elif record != saved:
                    raise RuntimeError(f"Resume overlap differs at raw row {row}, after_step={bool(after_step)}")
                if after_step and row + 1 == resume_row:
                    stream.writelines(json.dumps(item) + "\n" for item in prefix)
                    stream.flush()
                    staging.rename(pending)
                    print(
                        f"Verified overlap rows {overlap_start}-{row}, resuming labels at raw row {resume_row}",
                        flush=True,
                    )
                return
            stream.write(json.dumps(record) + "\n")

        def skip_callback_render():
            nonlocal suppress_next_render
            skip = suppress_next_render
            suppress_next_render = False
            return skip

        # State restoration and recorded transitions must run before the resume
        # row. Skip label queries until the overlap unless backfilling an older schema.
        with og.sim.render_on_step(False), suppress_callback_render(og.sim, skip_callback_render):
            env.playback_episode(
                int(plan["group"].split("_")[1]), record_data=False, post_state_update_callback=collect
            )
        if call != 2 + 2 * plan["steps"]:
            raise RuntimeError(f"Unexpected callback schedule. Got {call} callbacks for {plan['steps']} steps")
    env.close_dataset()
    pending.rename(out / "relations.jsonl")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path, help="Raw HDF5 of the chosen task")
    parser.add_argument("--task", type=int, choices=sorted(TASK_SPECS), default=67, help="Challenge task number")
    parser.add_argument("out", type=Path, nargs="?", help="Fresh output directory for contact replay")
    parser.add_argument("--asset-root", type=Path, help="Check mounted target geometry in CPU preflight")
    parser.add_argument("--check", action="store_true", help="Print the resolved plan on CPU without importing OmniGibson")
    parser.add_argument("--resume-from", type=Path, help="Incomplete JSONL from a previous attempt")
    parser.add_argument("--resume-source", help="Original prefix path for provenance when using a container bind")
    parser.add_argument("--legacy-resume-sha256", help="Recording SHA-256 from the old attempt's inputs.sha256")
    args = parser.parse_args()
    spec = TASK_SPECS[args.task]
    plan = read_plan(args.raw.resolve(), spec["pairs"])
    plan["task"] = args.task
    with args.raw.open("rb") as stream:
        raw_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    prefix_header, prefix = (None, [])
    if args.resume_from:
        prefix_header, prefix = read_prefix(args.resume_from, plan, raw_sha256, args.legacy_resume_sha256)
    if args.check:
        if args.asset_root:
            plan["target_asset_md5"] = check_assets(plan, args.asset_root)
        legacy_prefix = bool(prefix) and "additional_names" not in prefix_header
        plan.update(raw_sha256=raw_sha256, resume_row=len(prefix) // 2,
                    pending_backfill_additional_rows=len(prefix) // 2 if legacy_prefix else 0)
        print(json.dumps(plan, indent=2))
    else:
        if args.out is None:
            parser.error("out is required for contact replay")
        args.out.mkdir(exist_ok=False)
        replay(args.raw.resolve(), args.out.resolve(), plan, raw_sha256, prefix_header, prefix,
               args.resume_source or (str(args.resume_from) if args.resume_from else None), spec["name"])


if __name__ == "__main__":
    main()
