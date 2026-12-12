"""Expose per-task replay prerequisites using the existing metadata-only audits."""
import csv
import json
from pathlib import Path
import sys

v = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1])
reserved = {11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96}
with (v / "coverage/INVENTORY.csv").open() as store:
    inventory = {int(row["task"]): row for row in csv.DictReader(store)}
plans = json.loads((v / "coverage/replay_specs.json").read_text())
preflight = json.loads((v / "coverage/replay_preflight.json").read_text())
assert set(inventory) == set(range(100))
all_tasks = []
for task, row in sorted(inventory.items()):
    spec = plans.get(str(task), {})
    check = preflight.get(str(task), {})
    record = {"task": task, "name": row["task_id"], "scene": row["scene"], "goal": row["goal_predicates"].split("|"),
              "published_episodes_reported": int(row["n_demo_episodes"]),
              "open_annotation_targets": list(filter(None, row["open_skill_targets"].split("|"))),
              "label_split": "test_heldout_task" if task in reserved else "development"}
    if spec:
        blockers = []
        if not check.get("replayable_without_binds"):
            blockers.append("recording-matched USD binds required")
        if spec["wildcard_pairs"]:
            blockers.append("resolve all wildcard instances and verify asset binding")
        if spec["og_version"] == "1.2.0-alpha":
            blockers.append("old recording replay compatibility unverified")
        record["relation"] = {"pairs": spec["pairs"], "wildcard_pairs": spec["wildcard_pairs"],
                              "recording_version": spec["og_version"], "model_checks": check.get("objects", {}),
                              "conditions": blockers}
    all_tasks.append(record)
summary = {
    "tasks": all_tasks,
    "heldout_tasks": sorted(reserved),
    "toggle_development": [r["task"] for r in all_tasks if r["task"] not in reserved and "toggled_on" in r["goal"]],
    "relation_development": [r["task"] for r in all_tasks if r["task"] not in reserved and "relation" in r],
}
content = json.dumps(summary, indent=2) + "\n"
if out.exists():
    assert out.read_text() == content
else:
    with out.open("x") as handle:
        handle.write(content)
print("100 tasks inventoried;", len(summary["relation_development"]), "development tasks with spatial atoms.")
