"""Stage 0 / Workstream 2: phase-to-predicate mapping for selected new-50 challenge tasks.

Read-only, CPU-only, no simulator. Inputs (all local):
  * planner phase sequences: new50_phase_plans.json read with `git show` from the commit that the submission
    PhasePlanner's plans were copied into (PLANS_COMMIT, branch origin/feat/phase-done-detector);
  * annotated skill segments for all 200 demos per task: grasp_marker_inventory/.../skill_segments.jsonl
    (pinned HF 2026-challenge-demos revision 4f50b447...);
  * BDDL goal conjuncts: bddl_predicate_coverage/results/task_details.json;
  * BDDL scope -> scene-name map: og/data/2026-challenge-task-instances/.../<task>_0_0_template.json inst_to_name.

Outputs (never overwrite existing files unless --force):
  * ../evidence/phase_mapping_auto.csv          automatic columns (phase_predicate_annotate.py adds judgments)
  * ../evidence/phase_mapping_task_stats.json   per-task ordering / support statistics
  * ../evidence/phase_mapping_inputs.sha256     provenance hashes

What this script CANNOT establish: whether the postcondition is physically satisfied at the end of each demo phase
(that needs contact-enabled replay). `support_*` columns measure annotation agreement across demos, not physics.
"""
from __future__ import annotations

import argparse
import collections
import csv
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.abspath(os.path.join(HERE, "..", ".."))           # research_gap_audit/
PC = os.path.abspath(os.path.join(AUDIT, ".."))                    # predicate_classifier/
REPO = os.path.abspath(os.path.join(PC, ".."))
SEGMENTS = os.path.join(PC, "grasp_marker_inventory/evidence/validated_inventory/skill_segments.jsonl")
TASK_DETAILS = os.path.join(PC, "bddl_predicate_coverage/results/task_details.json")
INSTANCES = "/mnt/lustre/koa/scratch/lmoroz/og/data/2026-challenge-task-instances/scenes"
PLANS_COMMIT = "f15b93a9e3b5769845332f8e8203c29bcedfe53e"
PLANS_PATH = "challenge_experiments/phase_done/new50_phase_plans.json"

SELECTED = [  # task name -> selection reason (see PHASE_PREDICATE_MAPPING.md section 1)
    ("store_batteries", "drawer open/close + pick + place inside; obstacle (chair) phases; bimanual double pick"),
    ("store_honey", "drawer open/close + intermediate place-on staging + place inside"),
    ("put_together_a_basic_pruning_kit", "lid open/close + two place-inside; goal requires closed lid"),
    ("cleaning_up_branches_and_twigs", "lid open/close + bimanual pick + place inside (recycling bin)"),
    ("boxing_food_after_dinner", "door open/close (cabinet, fridge) + place on/in + pour; goal requires closed fridge"),
    ("putting_dirty_dishes_in_sink", "access articulations (lid, door) + stacking placements"),
    ("rearrange_your_room", "place-on surfaces only (bed, nightstand); forpairs goal; push phase"),
    ("collecting_aluminum_cans", "pick + place inside, no articulation; most-studied task (StateReplanner)"),
    ("carrying_out_garden_furniture", "door open (access only) + place on next to (nextto exploratory)"),
]

ARTIC = {"open door", "open drawer", "open lid", "close door", "close drawer", "close lid"}


def sh(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, cwd=REPO).stdout


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def flat(args):
    out = []
    for a in args:
        out += flat(a) if isinstance(a, list) else [a]
    return out


def token(seg):
    return (seg["descriptions"][0], json.dumps(seg["object_arguments"][0]))


def lcs_align(a, b):
    """Indices of a that are part of one LCS alignment with b (standard DP, backtrack preferring a-order)."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = dp[i + 1][j + 1] + 1 if a[i] == b[j] else max(dp[i + 1][j], dp[i][j + 1])
    i = j = 0
    hit = set()
    while i < n and j < m:
        if a[i] == b[j]:
            hit.add(i); i += 1; j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return hit, dp[0][0]


def template_scope(task):
    f = glob.glob(os.path.join(INSTANCES, "*", "json", f"*_task_{task}_0_0_template.json"))
    if len(f) != 1:
        raise RuntimeError(f"template for {task}: {f}")
    d = json.load(open(f[0]))
    scene_cat = {k: v["args"].get("category", "") for k, v in d["objects_info"]["init_info"].items()}
    return d["metadata"]["task"]["inst_to_name"], f[0], scene_cat


def resolve(arg, scene_cat, scope_names):
    """(scene candidates, in-BDDL-scope candidates, method) for one annotation argument.
    exact = an object of that name exists; category = scene objects of exactly that category;
    stem = annotation word is a suffix/prefix stem of the category (e.g. 'chair' -> straight_chair, 'sink' ->
    drop_in_sink, 'kitchen_door' -> door). Stem matches are an analyst heuristic and are flagged."""
    if arg in scene_cat:
        return [arg], [arg] if arg in scope_names else [], "exact"
    cands = sorted(k for k, c in scene_cat.items() if c == arg)
    method = "category"
    if not cands:
        cands = sorted(k for k, c in scene_cat.items()
                       if c.endswith("_" + arg) or arg.endswith("_" + c) or c.startswith(arg + "_"))
        method = "stem" if cands else "unresolved"
    return cands, [c for c in cands if c in scope_names], method


def synsets_for(cands, inst_to_name):
    rev = collections.defaultdict(list)
    for syn, name in inst_to_name.items():
        rev[name].append(syn)
    return sorted({re.sub(r"_\d+$", "", s) for c in cands for s in rev.get(c, [])})


def goal_hits(pred, syn_lists, conjuncts):
    """Goal conjuncts that contain the predicate and every argument's synset base (string match, reviewed by hand)."""
    hits = []
    for c in conjuncts:
        if not re.search(r"\(%s\s" % re.escape(pred), c):
            continue
        if all(any(s.split(".")[0] in c for s in syns) for syns in syn_lists if syns):
            if all(syns for syns in syn_lists):
                hits.append(c)
    return hits


def mapping_for(desc, args):
    """(primary predicate expression, args used, desired, transition, role). Rule table, see MD section 2."""
    a = flat(args)
    if desc == "move to":
        return ("none (navigation)", [], "", "", "existing advancement")
    if desc == "pick up from":
        return ("grasped", [a[0]], "true", "F->T", "oracle-only (grasped)")
    if desc == "place in":
        return ("inside AND NOT grasped", [a[0], a[1]], "true", "inside F->T; grasped T->F", "learned+oracle")
    if desc == "place on":
        return ("ontop AND NOT grasped", [a[0], a[1]], "true", "ontop F->T; grasped T->F", "learned+oracle")
    if desc == "place on next to":
        return ("ontop AND NOT grasped (+nextto exploratory)", [a[0], a[1], a[2]], "true",
                "ontop F->T; grasped T->F; nextto F->T", "learned+oracle (nextto exploratory)")
    if desc.startswith("open "):
        return ("open", [a[0]], "true", "F->T", "learned+oracle")
    if desc.startswith("close "):
        return ("open", [a[0]], "false", "T->F", "learned+oracle")
    return ("none (outside vocabulary)", [], "", "", "existing advancement")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out_auto = os.path.join(AUDIT, "stage0", "evidence", "phase_mapping_auto.csv")
    out_stats = os.path.join(AUDIT, "stage0", "evidence", "phase_mapping_task_stats.json")
    out_sha = os.path.join(AUDIT, "stage0", "evidence", "phase_mapping_inputs.sha256")
    for p in (out_auto, out_stats):
        if os.path.exists(p) and not a.force:
            sys.exit(f"refusing to overwrite {p} (use --force)")
    os.makedirs(os.path.dirname(out_stats), exist_ok=True)

    plans = json.loads(sh(["git", "show", f"{PLANS_COMMIT}:{PLANS_PATH}"]))
    details = {t["task_id"]: t for t in json.load(open(TASK_DETAILS))["tasks"]}
    want = {n: plans[n]["task_id"] for n, _ in SELECTED}
    prefixes = tuple('"annotation_path":"annotations/task-%04d/' % i for i in want.values())
    eps = collections.defaultdict(lambda: collections.defaultdict(list))
    with open(SEGMENTS) as f:
        for line in f:
            if not any(p in line[:80] for p in prefixes):
                continue
            r = json.loads(line)
            tid = int(r["annotation_path"].split("task-")[1][:4])
            eps[tid][r["annotation_path"]].append(r)

    rows, stats, prov = [], {}, {}
    for task, reason in SELECTED:
        tid = want[task]
        plan = plans[task]
        inst = int(re.search(r"__i(\d+)__", plan["source"]).group(1))
        src_ap = "annotations/task-%04d/episode_%04d%04d.json" % (tid, tid, inst * 10)
        task_eps = {k: sorted(v, key=lambda r: (r["frame_start"], r["skill_index"])) for k, v in eps[tid].items()}
        src = task_eps[src_ap]
        assert len(src) == len(plan["phases"]), (task, len(src), len(plan["phases"]))
        inst_to_name, tpl, scene_cat = template_scope(task)
        prov[task] = {"template": tpl, "template_sha256": sha256_file(tpl)}
        scope_names = set(inst_to_name.values())
        conj = details[task]["goal_conjuncts"]
        plan_tok = [token(s) for s in src]
        seqs = {k: [token(s) for s in v] for k, v in task_eps.items()}
        n_eps = len(seqs)
        # ordering statistics
        exact = sum(1 for s in seqs.values() if s == plan_tok)
        verbs_plan = [t[0] for t in plan_tok]
        verbs_exact = sum(1 for s in seqs.values() if [t[0] for t in s] == verbs_plan)
        aligned = collections.Counter()
        lcs_ratio = []
        for s in seqs.values():
            hit, L = lcs_align(plan_tok, s)
            aligned.update(hit)
            lcs_ratio.append(L / max(len(plan_tok), len(s)))
        occ_plan = collections.Counter()
        demo_counts = [collections.Counter(s) for s in seqs.values()]
        lengths = sorted(len(s) for s in seqs.values())
        # articulation precedence checks across demos (open before first place-in of the same container, etc.)
        stats[task] = {"task_id": tid, "selection_reason": reason, "plan_source": plan["source"],
                       "source_annotation": src_ap, "n_demos": n_eps, "plan_phases": len(plan_tok),
                       "demo_phase_count_min_median_max": [lengths[0], lengths[len(lengths) // 2], lengths[-1]],
                       "demos_identical_to_plan_tokens": exact, "demos_identical_to_plan_verbs": verbs_exact,
                       "distinct_token_sequences": len({tuple(s) for s in seqs.values()}),
                       "mean_lcs_ratio": round(sum(lcs_ratio) / n_eps, 3), "goal_conjuncts": conj}
        for i, (ph, seg) in enumerate(zip(plan["phases"], src)):
            desc, args = seg["descriptions"][0], seg["object_arguments"][0]
            occ_plan[plan_tok[i]] += 1
            k = occ_plan[plan_tok[i]]
            support_count = sum(1 for c in demo_counts if c[plan_tok[i]] >= k) / n_eps
            support_order = aligned[i] / n_eps
            pred, pargs, desired, trans, role = mapping_for(desc, args)
            res = [resolve(x, scene_cat, scope_names) for x in pargs]
            syns = [synsets_for(r[1], inst_to_name) for r in res]
            base_pred = pred.split()[0]
            ghits = goal_hits(base_pred, syns, conj) if base_pred in ("inside", "ontop", "open") else []
            # predicate conflict: annotation says "in" but the BDDL goal relates the same pair with ontop (or vice versa)
            other = {"inside": "ontop", "ontop": "inside"}.get(base_pred)
            conflict = goal_hits(other, syns, conj) if other else []
            rows.append({
                "task_id": tid, "task": task, "plan_idx": i, "skill_index": seg["skill_index"],
                "skill": desc, "planner_label": ph["label"],
                "annotated_args": json.dumps(args), "manipulating": json.dumps(seg["manipulating_objects"]),
                "predicate": pred, "pred_args": json.dumps(pargs), "desired": desired, "transition": trans,
                "role": role,
                "scene_candidates": json.dumps([len(r[0]) for r in res]),
                "resolution": json.dumps([r[2] for r in res]),
                "bddl_scope_candidates": json.dumps([r[1] for r in res]),
                "bddl_synsets": json.dumps(syns),
                "goal_conjunct_match": " | ".join(ghits),
                "goal_predicate_conflict": " | ".join(conflict),
                "support_count": round(support_count, 3), "support_order": round(support_order, 3),
                "dur_q50_s": ph.get("dur_q50_s"), "dur_q90_s": ph.get("dur_q90_s"),
            })
    fields = list(rows[0].keys())
    with open(out_auto, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    json.dump(stats, open(out_stats, "w"), indent=1)
    with open(out_sha, "w") as f:
        f.write(f"plans git {PLANS_COMMIT}:{PLANS_PATH} blob {sh(['git', 'rev-parse', f'{PLANS_COMMIT}:{PLANS_PATH}']).strip()}\n")
        for p in (SEGMENTS, TASK_DETAILS):
            f.write(f"{sha256_file(p)}  {p}\n")
        for t, v in prov.items():
            f.write(f"{v['template_sha256']}  {v['template']}\n")
    print(f"{len(rows)} rows -> {out_auto} ; stats -> {out_stats}")


if __name__ == "__main__":
    main()
