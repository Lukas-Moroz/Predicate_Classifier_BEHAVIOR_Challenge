"""Distinct grounded BDDL goal atoms per challenge task (problem0, official bddl.activity compile; copied from
bddl_predicate_coverage/analyze_predicate_coverage.compile_grounded). Output goal_atoms.json:
{task_index: {"task_id": ..., "atoms": [[pred, polarity, arg1, (arg2)], ...]}}. These are the scope instances
(e.g. can__of__soda.n.01_1) that a label builder or replay queries; raw recordings map them to scene names
via scene_file metadata task.inst_to_name."""
import contextlib, io, json, sys
from pathlib import Path
from bddl.activity import Conditions, get_goal_conditions, get_object_scope
from bddl.condition_evaluation import Implication, Negation
from bddl.predicates import Predicate
C = Path(__file__).resolve().parent; R = C.parents[2]
tasks = json.load(open(R / "docs/challenge/task_data.json"))["tasks"]
out = {}
for i, t in enumerate(tasks):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            conds = Conditions(t["id"], 0, "behavior-1k")
            scope = get_object_scope(conds)
            heads = get_goal_conditions(conds, scope, generate_ground_options=False) or []
    except Exception as e:
        out[i] = {"task_id": t["id"], "error": repr(e)}; continue
    atoms = set()
    def walk(n, neg):
        if isinstance(n, Predicate): atoms.add((n.STATE_NAME, "-" if neg else "+", *n.inputs)); return
        if isinstance(n, Implication): walk(n.children[0], not neg); walk(n.children[1], neg); return
        flip = isinstance(n, Negation)
        for ch in n.children:
            for c in (ch if isinstance(ch, list) else [ch]): walk(c, neg ^ flip)
    for h in heads: walk(h, False)
    out[i] = {"task_id": t["id"], "atoms": sorted(map(list, atoms))}
json.dump(out, open(C / "goal_atoms.json", "w"), indent=0)
print(len(out), sum("error" in v for v in out.values()), "errors")
