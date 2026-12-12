"""Count ground-truth progress/regression events in shadow rollouts (stdlib only).
usage: python3 count_events.py <runs_dir>
"""
import glob, json, os, sys, collections

runs = sys.argv[1]
tot = collections.Counter()
per_task = collections.defaultdict(collections.Counter)
for d in sorted(glob.glob(os.path.join(runs, "*", "shadow", "*"))):
    f = os.path.join(d, "steps.jsonl")
    if not os.path.exists(f):
        continue
    task = os.path.basename(d).rsplit("_", 2)[0]
    c = per_task[task]
    c["episodes"] += 1
    prev_pred, prev_held = None, None
    ever_held, ever_in = set(), set()
    n = 0
    with open(f) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except Exception:
                continue
            n += 1
            pred = r.get("pred", {}) or {}
            held = set(v for v in (r.get("held") or {}).values() if v)
            if prev_pred is not None:
                for k, v in pred.items():
                    pv = prev_pred.get(k)
                    if pv == 0 and v == 1:
                        c["atom_became_true"] += 1
                    elif pv == 1 and v == 0:
                        c["atom_became_false (undo)"] += 1
                for o in prev_held - held:
                    # released: was it deposited (some inside atom with this obj true now)?
                    dep = any(v == 1 and o.split("/")[-1] in k for k, v in pred.items())
                    c["release_into_goal" if dep else "release_not_in_goal (drop)"] += 1
                for o in held - prev_held:
                    c["grasp"] += 1
                    if o in ever_held:
                        c["regrasp_same_obj"] += 1
            ever_held |= held
            for k, v in pred.items():
                if v == 1:
                    ever_in.add(k)
            prev_pred, prev_held = pred, held
    c["steps"] += n
    final_true = sum(1 for v in (prev_pred or {}).values() if v == 1)
    c["atoms_true_at_end"] += final_true
    c["atoms_total"] += len(prev_pred or {})
    if ever_held and final_true == 0:
        c["eps_held_something_but_0_goal_atoms"] += 1
    if final_true == len(prev_pred or {}) and prev_pred:
        c["eps_all_atoms_true"] += 1

for t, c in per_task.items():
    print(f"== {t}")
    for k, v in c.items():
        print(f"  {k}: {v}")
