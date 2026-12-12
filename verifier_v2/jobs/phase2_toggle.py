"""Build unary predicates using the audited raw-state decoder and existing crop rules."""
import json
import os
from pathlib import Path
import sys

import pandas as pd

v = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(v / "data_state")]
import build_toggles as toggle
import fetch_state_tasks as fetch
import state_data as data
from phase2_splits import RESERVED, for_task
from phase2_frozen import build as build_frozen
# AttachedTo serializes one parent UUID. Decode it only to locate ToggledOn
# and validate the end of the recorded object entry.
data.SIZES = {**data.SIZES, "AttachedTo": 1}

root, out = Path(sys.argv[1]), Path(sys.argv[4])
task, count = map(int, sys.argv[2:4])
predicate = sys.argv[5]
assert predicate in {"toggled_on", "frozen"} and 0 <= task < 100 and task not in RESERVED
goals = json.loads((v / "coverage/goal_atoms.json").read_text())[str(task)]
targets = sorted({atom[2] for atom in goals["atoms"] if atom[0] == predicate and len(atom) == 3})
assert targets and not any(instance.endswith("_*") for instance in targets), goals
fetch.HERE = root
original_fetch = fetch.fetch
def fetch_with_cache(group, member, headers):
    for directory in data.ROOTS:
        path = directory / "raw" / group / member
        if path.is_file() and path.stat().st_size:
            return path
    return original_fetch(group, member, headers)
fetch.fetch = fetch_with_cache
data.ROOTS = [root, v / "data", v / "data_relational", v / "data_state", v / "coverage/raw_scan"]
toggle.TASK_NAMES[task] = goals["task_id"]
if os.environ.get("STATE_CACHED_ONLY") != "1":
    original_args = sys.argv
    try:
        sys.argv = [original_args[0], str(task), "--episodes", str(count)]
        fetch.main()
    finally:
        sys.argv = original_args

splits = for_task(task)
for episode in data.episodes(task, count):
    episode_id = episode["episode_index"]
    episode_out = out / str(episode_id)
    if (episode_out / "READY").exists():
        continue
    episode_out.mkdir(parents=True, exist_ok=True)
    split = splits.get((task, episode_id), "train")
    rows, sidecar, provenance = [], [], []
    for instance in targets:
        name = instance.rsplit("_", 1)[0].split(".", 1)[0].replace("__", " ")
        if predicate == "toggled_on":
            if task in data.TARGETS and data.TARGETS[task][0] == instance:
                target = data.TARGETS[task]
            else:
                target = (instance, name, f"the {name} is turned on")
            toggle.TARGETS = {task: target}
            samples, extras, info = toggle.build_episode(task, episode, split)
            for extra in extras:
                raw = extra["toggle_value_raw"]
                extra["label_state"] = -1 if raw is None else int(raw)
        else:
            samples, extras, info = build_frozen(task, episode, split, instance, name)
        assert samples and any(sample["label"] in (0, 1) for sample in samples), (task, episode_id, instance)
        rows.extend(samples)
        sidecar.extend(dict(row, role="target") for row in extras)
        provenance.append(info)
    samples = pd.DataFrame(rows)
    side = pd.DataFrame(sidecar)
    assert samples.sample_id.is_unique and samples.sample_id.equals(side.sample_id)
    assert side.raw_row.eq(side.frame_in_episode - 2).all()
    assert samples.label.eq(side.label_state).all()
    samples.to_parquet(episode_out / "samples.parquet", index=False)
    side.to_parquet(episode_out / "samples_extra.parquet", index=False)
    (episode_out / "episodes.json").write_text(json.dumps(provenance, indent=2, default=str) + "\n")
    (episode_out / "READY").touch()
    print(predicate, task, episode_id, split, samples.label.value_counts().to_dict(), flush=True)
