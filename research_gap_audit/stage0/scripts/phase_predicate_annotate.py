"""Stage 0 / WS2 step 2: add analyst-judgment columns to the automatic mapping and write PHASE_PREDICATE_MAPPING.csv.

Every judgment is either a RULE (applies by skill / grounding pattern) or an OVERRIDE keyed by (task, plan_idx) with a
written reason. Nothing here is a physical measurement: `transition_verified` is always "no (needs contact-enabled
replay)". Refuses to overwrite the final CSV unless --force.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.abspath(os.path.join(HERE, "..", ".."))
AUTO = os.path.join(AUDIT, "stage0", "evidence", "phase_mapping_auto.csv")
OUT = os.path.join(AUDIT, "PHASE_PREDICATE_MAPPING.csv")

OPEN_NOTE = ("BDDL Open = ANY joint >5% of range past closed end (predicate_implementation_audit S50/S53): fires when "
             "barely ajar; not a readiness check for the next placement; multi-part objects may already be Open at start")
INSIDE_NOTE = "inside = AABB-centre-in-cavity; true while still held, hence the AND NOT grasped term"
ONTOP_NOTE = "ontop needs contact-enabled replay/runtime (official replay disables contacts)"

# (task, plan_idx) -> dict of column overrides, each with a reason in 'notes'
OVERRIDES = {
    # incidental obstacle phases: chair is not in the BDDL scope; 6 scene chairs; ontop(chair, floors) holds before pick
    **{(t, i): {"goal_relevance": "incidental (obstacle; object outside BDDL scope)", "clean_postcondition": "partial",
                "stage1_suitability": "exclude",
                "notes": "chair moved out of the way; not in BDDL scope (6 scene chairs); place-on-floors is satisfied by "
                         "any drop, so the check carries no task information"}
       for t, idxs in {"store_batteries": (1, 3, 10, 12), "store_honey": (1, 3, 9, 11)}.items() for i in idxs},
    ("store_honey", 7): {"goal_relevance": "staging (goal object, intermediate support not in BDDL scope)",
                         "clean_postcondition": "yes", "stage1_suitability": "secondary",
                         "notes": "jar parked on breakfast table (2 instances, not in scope) to clear the chair; clean "
                                  "ontop for the annotated jar, but not a goal atom"},
    ("store_batteries", 7): {"clean_postcondition": "partial", "stage1_suitability": "primary (with binding rule)",
                             "ambiguity": "category 'bottom_cabinet': 6 scene instances, 2 in BDDL scope (exists-cabinet "
                                          "goal); bind to the in-scope cabinet nearest the base at phase start",
                             "goal_relevance": "access (not a goal atom; goal = exists cabinet: all batteries inside)"},
    ("store_batteries", 19): {"clean_postcondition": "partial", "stage1_suitability": "primary (with binding rule)",
                              "ambiguity": "same cabinet binding as phase 7; must be the cabinet that was opened",
                              "goal_relevance": "tidy (not in goal)"},
    ("store_honey", 15): {"goal_relevance": "access (not a goal atom)"},
    ("store_honey", 17): {"goal_relevance": "tidy (not in goal)"},
    ("cleaning_up_branches_and_twigs", 1): {"goal_relevance": "access (not a goal atom)"},
    ("cleaning_up_branches_and_twigs", 16): {"goal_relevance": "tidy (not in goal)",
                                             "visibility": "lid visible; branches inside become hidden once closed"},
    ("boxing_food_after_dinner", 1): {"goal_relevance": "access (not a goal atom)",
                                      "ambiguity": "7 bottom_cabinet_no_top instances in scene, 1 in BDDL scope"},
    ("boxing_food_after_dinner", 4): {"goal_relevance": "tidy (not in goal)",
                                      "ambiguity": "7 bottom_cabinet_no_top instances in scene, 1 in BDDL scope"},
    ("boxing_food_after_dinner", 3): {"goal_relevance": "staging (goal object on intermediate support)",
                                      "stage1_suitability": "secondary"},
    ("boxing_food_after_dinner", 9): {"notes": "goal ontop(plate, sink); team's reviewed detector confirms these with "
                                               "OnTop after release (astra_phase README v7)"},
    ("boxing_food_after_dinner", 14): {"predicate": "ontop AND NOT grasped", "clean_postcondition": "partial",
                                       "goal_relevance": "goal (BDDL uses ontop although the annotation says 'place in')",
                                       "ambiguity": "annotation verb 'place in' vs BDDL goal ontop(plate, sink): map to "
                                                    "the BDDL predicate, never the verb",
                                       "stage1_suitability": "primary (BDDL predicate, not verb)"},
    **{("boxing_food_after_dinner", i): {"stage1_suitability": "exclude", "notes": "pour is outside the vocabulary; "
                                                                                   "taco-in-plate has no Inside goal"}
       for i in (8, 13)},
    **{("putting_dirty_dishes_in_sink", i): {"goal_relevance": "access (object outside BDDL scope)",
                                             "clean_postcondition": "partial", "stage1_suitability": "exclude",
                                             "ambiguity": "articulated access object not in BDDL scope; "
                                                          "flipup_countertop unresolved as a category, kitchen_door "
                                                          "matches 3 scene doors"}
       for i in (4, 6, 14, 16)},
    **{("putting_dirty_dishes_in_sink", i): {"predicate": "inside(X, sink) AND NOT grasped  [annotation: ontop(X, X')]",
                                             "goal_relevance": "goal (BDDL requires inside sink for every bowl/plate)",
                                             "clean_postcondition": "partial", "stage1_suitability": "exclude",
                                             "ambiguity": "stacking: annotated ontop(dish, dish) but goal is "
                                                          "inside(dish, sink); whether the stacked dish's AABB centre is "
                                                          "inside the sink cavity is unverified"}
       for i in (9, 19)},
    **{("rearrange_your_room", i): {"clean_postcondition": "partial", "stage1_suitability": "secondary",
                                    "ambiguity": "forpairs goal: one pillow per bed (2 beds, 2 pillows); the phase "
                                                 "check must exclude the bed already occupied"}
       for i in (5, 9)},
    ("rearrange_your_room", 7): {"stage1_suitability": "exclude", "notes": "push-to: outside vocabulary"},
    ("rearrange_your_room", 13): {"goal_relevance": "goal (exists stand.n.04; nightstand category -> stand.n.04 in "
                                                    "category_mapping.csv)",
                                  "ambiguity": "3 nightstands in scene; any one satisfies the exists",
                                  "clean_postcondition": "yes", "stage1_suitability": "primary",
                                  "notes": "goal match done by hand: the string matcher cannot see category->synset "
                                           "for out-of-scope exists targets"},
    ("carrying_out_garden_furniture", 1): {"goal_relevance": "access (object outside BDDL scope)",
                                           "clean_postcondition": "partial", "stage1_suitability": "exclude",
                                           "ambiguity": "'slide_door' stem-matches 10 scene doors; none in scope"},
    ("carrying_out_garden_furniture", 5): {"goal_relevance": "goal (ontop(lawn_chair, floor.n.01_2)); nextto(pool) "
                                                             "not in goal",
                                           "clean_postcondition": "partial", "stage1_suitability": "secondary",
                                           "ambiguity": "'floors' = 22 scene floors, 2 in scope; goal names the "
                                                        "specific floor.n.01_2 (floors_pyoemr_0); nextto exploratory"},
}


def rules(r):
    skill, pred = r["skill"], r["predicate"]
    scope = json.loads(r["bddl_scope_candidates"]) if r["bddl_scope_candidates"] else []
    n_scope = [len(x) for x in scope]
    out = {"goal_relevance": "", "composite_postcondition": "", "visibility": "", "ambiguity": "",
           "clean_postcondition": "", "stage1_suitability": "", "transition_verified": "", "notes": ""}
    if skill == "move to":
        out.update(goal_relevance="n/a", clean_postcondition="no", stage1_suitability="exclude (existing mechanism)",
                   notes="navigation: no BDDL outcome; nextto is exploratory and not forced here")
        return out
    if pred.startswith("none"):
        out.update(goal_relevance="n/a", clean_postcondition="no", stage1_suitability="exclude",
                   notes=f"'{skill}' has no postcondition in {{open, inside, ontop, grasped}}")
        return out
    out["transition_verified"] = "no (needs contact-enabled replay)"
    out["goal_relevance"] = "goal" if r["goal_conjunct_match"] else "not a goal atom"
    if skill == "pick up from":
        x = json.loads(r["pred_args"])[0]
        out["composite_postcondition"] = (f"grasped(robot, x) for some x of category '{x}' NOT held at phase start; "
                                          "held >= 0.5 s (team PhaseChecker HOLD_STEPS=15 / detector dwell)")
        out["visibility"] = "wrist cameras usually see the object in hand; oracle-only in Stage 1 (no learned model)"
        out["ambiguity"] = (f"{n_scope[0]} in-scope instances of the category; identity resolved by 'newly held'"
                            if n_scope and n_scope[0] > 1 else "single in-scope instance" if n_scope and n_scope[0] == 1
                            else "object outside BDDL scope")
        out["clean_postcondition"] = "yes" if n_scope and n_scope[0] >= 1 else "partial"
        out["stage1_suitability"] = "primary (oracle grasped)" if n_scope and n_scope[0] >= 1 else "exclude"
        out["goal_relevance"] = "enabling (grasp of a goal object)" if n_scope and n_scope[0] >= 1 else out["goal_relevance"]
        return out
    if skill.startswith("place"):
        x, d = json.loads(r["pred_args"])[:2]
        rel = "inside" if skill == "place in" else "ontop"
        out["composite_postcondition"] = (f"{rel}(x, {d}) AND NOT grasped(x), x = the '{x}' held at phase start "
                                          "(release then stable for the dwell)")
        out["visibility"] = ("destination usually in head view during release; contents of deep or lidded containers "
                             "can be hidden from some views" if rel == "inside" else "support surface usually visible")
        out["ambiguity"] = ("; ".join(f"arg{i}: {n} in-scope candidates" for i, n in enumerate(n_scope)))
        out["notes"] = INSIDE_NOTE if rel == "inside" else ONTOP_NOTE
        ok = n_scope and all(n >= 1 for n in n_scope[:2])
        out["clean_postcondition"] = "yes" if ok and r["goal_conjunct_match"] else ("partial" if ok else "partial")
        out["stage1_suitability"] = "primary" if ok and r["goal_conjunct_match"] else "secondary"
        return out
    if skill in ("open door", "open drawer", "open lid", "close door", "close drawer", "close lid"):
        o = json.loads(r["pred_args"])[0]
        out["composite_postcondition"] = f"open({o}) = {r['desired']}"
        out["visibility"] = "articulated part usually in head view; arm can occlude the part near the handle"
        out["ambiguity"] = (f"{n_scope[0]} in-scope instance(s)" if n_scope else "")
        out["notes"] = OPEN_NOTE
        ok = n_scope and n_scope[0] == 1
        out["clean_postcondition"] = "yes" if ok else "partial"
        out["stage1_suitability"] = "primary" if ok else "secondary"
        # polarity: goal_conjunct_match is a string match on "(open"; "(not (open X))" means the goal wants it CLOSED
        neg = [c for c in r["goal_conjunct_match"].split(" | ") if c.strip().startswith("(not (open")]
        pos = [c for c in r["goal_conjunct_match"].split(" | ") if c.strip() and not c.strip().startswith("(not")]
        if r["desired"] == "true":
            out["goal_relevance"] = ("goal" if pos else
                                     "access (goal requires it CLOSED at the end)" if neg else "access (not a goal atom)")
        else:
            out["goal_relevance"] = "goal (not open)" if neg else "tidy (not in goal)"
        return out
    raise ValueError(skill)


def main():
    if os.path.exists(OUT) and "--force" not in sys.argv:
        sys.exit(f"refusing to overwrite {OUT}")
    rows = list(csv.DictReader(open(AUTO)))
    for r in rows:
        extra = rules(r)
        ov = OVERRIDES.get((r["task"], int(r["plan_idx"])), {})
        for k, v in ov.items():
            if k == "notes" and extra.get("notes"):
                extra["notes"] = v + " | " + extra["notes"]
            elif k == "predicate":
                r["predicate"] = v
            else:
                extra[k] = v
        extra["override"] = "yes" if ov else ""
        r.update(extra)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()
