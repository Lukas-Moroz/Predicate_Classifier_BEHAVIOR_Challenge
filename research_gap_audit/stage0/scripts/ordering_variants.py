"""Stage 0 / WS2: how demos deviate from the planner's phase sequence (difflib opcodes over non-navigation tokens and
over full tokens). Read-only. Writes ../evidence/ordering_variants.json (refuses to overwrite)."""
import collections, difflib, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phase_predicate_mapping as M

def main():
    out = os.path.join(M.AUDIT, "stage0", "evidence", "ordering_variants.json")
    if os.path.exists(out) and "--force" not in sys.argv:
        sys.exit(f"refusing to overwrite {out}")
    plans = json.loads(M.sh(["git", "show", f"{M.PLANS_COMMIT}:{M.PLANS_PATH}"]))
    want = {n: plans[n]["task_id"] for n, _ in M.SELECTED}
    prefixes = tuple('"annotation_path":"annotations/task-%04d/' % i for i in want.values())
    eps = collections.defaultdict(lambda: collections.defaultdict(list))
    for line in open(M.SEGMENTS):
        if any(p in line[:80] for p in prefixes):
            r = json.loads(line); eps[int(r["annotation_path"].split("task-")[1][:4])][r["annotation_path"]].append(r)
    res = {}
    for task, _ in M.SELECTED:
        tid = want[task]; plan = plans[task]
        inst = int(re.search(r"__i(\d+)__", plan["source"]).group(1))
        src = "annotations/task-%04d/episode_%04d%04d.json" % (tid, tid, inst * 10)
        seqs = {k: [M.token(s) for s in sorted(v, key=lambda r: (r["frame_start"], r["skill_index"]))] for k, v in eps[tid].items()}
        nonnav = lambda s: [t for t in s if t[0] != "move to"]
        p_full, p_nn = seqs[src], nonnav(seqs[src])
        edits = collections.Counter()
        for k, s in seqs.items():
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=p_nn, b=nonnav(s), autojunk=False).get_opcodes():
                if tag != "equal":
                    edits[(tag, " ; ".join(f"{d} {a}" for d, a in p_nn[i1:i2]), " ; ".join(f"{d} {a}" for d, a in nonnav(s)[j1:j2]))] += 1
        res[task] = {"n_demos": len(seqs),
                     "identical_full": sum(s == p_full for s in seqs.values()),
                     "identical_non_navigation": sum(nonnav(s) == p_nn for s in seqs.values()),
                     "top_edits_vs_plan_non_navigation": [{"op": a, "plan": b, "demo": c, "n_demos": n} for (a, b, c), n in edits.most_common(8)]}
    json.dump(res, open(out, "w"), indent=1)
    for t, v in res.items():
        print("==", t, v["n_demos"], "identical full", v["identical_full"], "non-nav", v["identical_non_navigation"])
        for e in v["top_edits_vs_plan_non_navigation"][:5]:
            print("   ", e["n_demos"], e["op"], "| plan:", e["plan"][:90], "| demo:", e["demo"][:90])

if __name__ == "__main__":
    main()
