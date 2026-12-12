"""Coverage inventory of the 100 BEHAVIOR challenge tasks (task index = order in docs/challenge/task_data.json).
Inputs (read-only): bddl_predicate_coverage/results/task_predicate_matrix.csv (BDDL goal predicates, problem0),
docs/challenge/task_data.json (scene), labelled_existing.json (what verifier_v2 already labelled),
meta_episode_counts_85chunks.csv (HF demos meta; 85/100 chunks downloaded locally, all = 200 episodes),
data_open_v2/evidence/open_skill_inventory.jsonl (open/close skill annotations in first 8 episodes of every task).
Outputs: INVENTORY.csv, inventory_summary.json."""
import json, csv, collections
from pathlib import Path
import pandas as pd
C = Path(__file__).resolve().parent; V = C.parent; R = V.parents[1]
tasks = json.load(open(R / "docs/challenge/task_data.json"))["tasks"]
M = pd.read_csv(V.parent / "bddl_predicate_coverage/results/task_predicate_matrix.csv")
assert len(tasks) == len(M) == 100 and all(M.task_id[i] == tasks[i]["id"] for i in range(100)), "order mismatch"
ep = pd.read_csv(C / "meta_episode_counts_85chunks.csv").set_index("chunk")
skills = {json.loads(l)["task"]: json.loads(l) for l in open(V / "data_open_v2/evidence/open_skill_inventory.jsonl")}
lab = json.load(open(C / "labelled_existing.json"))
PREDS = ["inside","ontop","open","nextto","covered","real","toggled_on","cooked","contains","attached","under","touching","frozen","on_fire","filled"]
# label-cost class per predicate (how a frame label is obtained from the recordings)
CLASS = {"open": "A_joint_state", "toggled_on": "A_joint_state", "frozen": "A_thermal_state", "cooked": "A_thermal_state", "on_fire": "A_thermal_state",
         "inside": "B_pose_geometry_offline", "nextto": "B_pose_geometry_offline?", "under": "B_pose_geometry_offline?",
         "ontop": "C_contact_replay_gpu", "touching": "C_contact_replay_gpu",
         "covered": "D_particles", "contains": "D_particles", "filled": "D_particles",
         "attached": "E_attachment_joint", "real": "F_not_visual_existence"}
EXCL = {13,14,15,16,19,27,29,31,32,33,61,65,66,68,71,74,75,84,85,94,98}
OPEN_CATS = "fridge/microwave/top|bottom cabinet"
labelled = collections.defaultdict(dict)
for x in lab:
    labelled[x["task"]][x["predicate"]] = f'{x["source"]}:{x["eps"]}ep:{x["split"]}'
rows = []
for i, t in enumerate(tasks):
    m = M.iloc[i]
    goal = [p for p in PREDS if int(m[p]) > 0]
    sk = skills.get(i, {}).get("skills", {})
    open_targets = sorted({k.split("::")[1] for k in sk if k.startswith("open")})
    n_ep = int(ep.n[i]) if i in ep.index else 200
    note = []
    if i in EXCL: note.append("OPEN excluded: target category not handled (oven/washer/toolbox/laptop/door/car/sliding door/recycling bin/countertop)")
    if i == 4: note.append("OPEN excluded: held-out cabinet model lkxmne")
    rows.append(dict(task=i, task_id=t["id"], scene=t["scene_model"], family=m["family"], n_demo_episodes=n_ep,
                     goal_predicates="|".join(goal), label_classes="|".join(sorted({CLASS[p] for p in goal})),
                     open_skill_targets="|".join(open_targets), n_open_targets=len(open_targets),
                     labelled="|".join(f"{p}={v}" for p, v in sorted(labelled.get(i, {}).items())), notes="; ".join(note)))
pd.DataFrame(rows).to_csv(C / "INVENTORY.csv", index=False)
D = pd.DataFrame(rows)
summ = {"n_tasks": 100, "n_scenes": int(D.scene.nunique()), "scenes": D.scene.value_counts().to_dict(),
        "demo_episodes_total": int(D.n_demo_episodes.sum()),
        "tasks_with_open_skill_annotation": int((D.n_open_targets > 0).sum()),
        "goal_predicate_tasks": {p: int(D.goal_predicates.str.split("|").map(lambda g: p in g).sum()) for p in PREDS},
        "label_class_tasks": {c: int(D.label_classes.str.split("|").map(lambda g: c in g).sum()) for c in sorted(set(CLASS.values()))},
        "tasks_labelled_any": int((D.labelled != "").sum()),
        "labelled_by_predicate": {p: sorted(k for k, v in labelled.items() if p in v) for p in ["open","inside","toggled_on","ontop","nextto","touching","under"]},
        "tasks_goal_only_class_A_or_B": int(D.label_classes.map(lambda s: bool(s) and all(c.startswith(("A_","B_")) for c in s.split("|"))).sum()),
        "tasks_goal_only_class_ABC": int(D.label_classes.map(lambda s: bool(s) and all(c.startswith(("A_","B_","C_")) for c in s.split("|"))).sum())}
json.dump(summ, open(C / "inventory_summary.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
