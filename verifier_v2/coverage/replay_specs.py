"""Phase-2 prep: pair specs for contact replays / offline geometry, derived automatically from grounded BDDL goal atoms
(goal_atoms.json) and the raw scan (raw_scan/scan_<t>.json). Format matches data_relational/replay_relations_task.py
TASK_SPECS (pairs = (predicate, inst_a, inst_b)). Wildcard instances (cabinet.n.01_* = 'any instance') are listed
separately: they need every scene object of that category queried. Output replay_specs.json + printed summary."""
import json
from pathlib import Path
C = Path(__file__).resolve().parent
A = json.load(open(C / "goal_atoms.json"))
REL = ("inside", "ontop", "nextto", "under", "touching")
out = {}
for t, v in A.items():
    scan = json.load(open(C / f"raw_scan/scan_{t}.json"))
    pairs = sorted({(a[0], a[2], a[3]) for a in v["atoms"] if a[0] in REL and len(a) == 4})
    if not pairs: continue
    wild = sorted({x for p in pairs for x in p[1:] if x.endswith("_*")})
    out[t] = {"name": v["task_id"], "og_version": (scan.get("versions") or {}).get("omnigibson", {}).get("version"),
              "pairs": [p for p in pairs if not any(x.endswith("_*") for x in p[1:])],
              "wildcard_pairs": [p for p in pairs if any(x.endswith("_*") for x in p[1:])], "wildcards": wild,
              "objects": {k: scan["goal_objects"].get(k) for p in pairs for k in p[1:] if not k.endswith("_*")}}
json.dump(out, open(C / "replay_specs.json", "w"), indent=1)
n_pairs = sum(len(v["pairs"]) for v in out.values()); n_w = sum(len(v["wildcard_pairs"]) for v in out.values())
by_v = {}
for v in out.values(): by_v[v["og_version"]] = by_v.get(v["og_version"], 0) + 1
print(len(out), "tasks with relational goal atoms;", n_pairs, "concrete pairs;", n_w, "wildcard pairs; tasks by OG version", by_v)
