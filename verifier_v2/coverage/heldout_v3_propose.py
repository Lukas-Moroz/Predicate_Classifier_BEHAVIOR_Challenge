"""PROPOSAL (not final) for a reserved held-out task set v3, chosen before any new labels exist. Deterministic.
Rule:
 1. Keep the already-reserved held-out tasks: 11, 82, 83, 85, 86, 89.
 2. Hold out exactly ONE whole unseen scene: among scenes with >= 5 tasks and ZERO tasks labelled anywhere in
    verifier_v2, the SMALLEST (fewest tasks; ties by name) -> hotel_suite_large (5). Larger unlabelled scenes
    (house_double_floor_upper, 10 tasks) stay in the pool so training keeps their diversity.
 3. Every other scene with no held-out task gets 1 task, drawn with numpy RandomState(SEED) among its tasks that are
    unlabelled and whose goal has >= 1 predicate of class A/B/C (labelable from state/pose/contacts).
 4. If no held-out task has a thermal (cooked/frozen) goal predicate, draw 1 unlabelled cooked task (same seed stream).
Reads INVENTORY.csv only (BDDL goals + scenes + existing-label status); no labels or images."""
import json
import numpy as np, pandas as pd
from pathlib import Path
SEED = 20261202
C = Path(__file__).resolve().parent
D = pd.read_csv(C / "INVENTORY.csv").fillna("")
rng = np.random.RandomState(SEED)
reserved = [11, 82, 83, 85, 86, 89]
held = {t: "reserved (existing)" for t in reserved}
lab_scenes = set(D[D.labelled != ""].scene)
unseen = sorted(((len(g), s) for s, g in D.groupby("scene") if len(g) >= 5 and s not in lab_scenes))
if unseen:
    s0 = unseen[0][1]
    for t in D[D.scene == s0].task: held[int(t)] = f"whole unseen scene {s0}"
ok = lambda r: r.labelled == "" and any(c[:2] in ("A_", "B_", "C_") for c in r.label_classes.split("|") if c)
for s in sorted(D.scene.unique()):
    if any(D.set_index("task").loc[t, "scene"] == s for t in held): continue
    cand = sorted(int(r.task) for r in D[D.scene == s].itertuples() if ok(r))
    if cand: t = int(cand[rng.randint(len(cand))]); held[t] = f"scene stratum {s} (1 of {len(cand)} candidates)"
therm = lambda t: any(p in ("cooked", "frozen") for p in D.set_index("task").loc[t, "goal_predicates"].split("|"))
if not any(therm(t) for t in held):
    cand = sorted(int(r.task) for r in D.itertuples() if r.labelled == "" and "cooked" in r.goal_predicates.split("|"))
    if cand: t = int(cand[rng.randint(len(cand))]); held[t] = f"thermal stratum cooked (1 of {len(cand)})"
H = D[D.task.isin(held)].assign(reason=lambda x: x.task.map(held))
out = H[["task", "task_id", "scene", "goal_predicates", "labelled", "reason"]].sort_values("task")
out.to_csv(C / "heldout_v3_proposal.csv", index=False)
cov = {p: int(out.goal_predicates.str.split("|").map(lambda g: p in g).sum()) for p in ["inside","ontop","open","nextto","toggled_on","cooked","frozen","under","touching","covered"]}
print(json.dumps({"seed": SEED, "n": len(out), "pct": len(out) / len(D), "tasks": out.task.tolist(), "scenes": out.scene.value_counts().to_dict(), "goal_predicate_coverage": cov}, indent=1))
print(out.to_string(index=False))
