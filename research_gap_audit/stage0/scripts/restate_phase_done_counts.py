"""Stage 0 / WS3: restate the phase_done event-level counts as confusion tables and check the 73 % / 34 % arithmetic.

This is NOT a reproduction: the only local input is the committed aggregate SUMMARY.txt (git object below). Per-rollout
firing times and per-sample scores are in gs://behavior-26/models/phase_done_20261016/results/ (not reachable here),
so per-skill or per-task event-level tables cannot be built. Writes ../evidence/phase_done_restated.json.
"""
import json
import os
import re
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
SPEC = "f15b93a9e3b5769845332f8e8203c29bcedfe53e:challenge_experiments/phase_done/results/SUMMARY.txt"
OUT = os.path.join(os.path.dirname(__file__), "..", "evidence", "phase_done_restated.json")

if os.path.exists(OUT) and "--force" not in sys.argv:
    sys.exit(f"refusing to overwrite {OUT}")
txt = subprocess.run(["git", "show", SPEC], cwd=REPO, check=True, capture_output=True, text=True).stdout
pat_s = re.compile(r"(?P<who>src/phase\+fallback|current hold rule): successful attempts (?P<n>\d+): on time \(-1\.\.\+5 s\) "
                   r"(?P<on>\d+), early (?P<early>\d+), late (?P<late>\d+), never (?P<never>\d+); median delay (?P<med>[\d.]+) s\s+"
                   r"failed attempts (?P<nf>\d+): fired anyway \(would hand over a stuck phase\) (?P<fired>\d+)")
out = {"source": SPEC, "note": "aggregate counts only; validation split of 784 single-phase follower rollouts"}
for m in pat_s.finditer(txt):
    d = {k: (float(v) if k == "med" else int(v)) for k, v in m.groupdict().items() if k != "who"}
    assert d["on"] + d["early"] + d["late"] + d["never"] == d["n"], d
    name = "phase_done_model" if m["who"].startswith("src") else "hold_rule_replayed"
    out[name] = {
        "successful_attempts": {"n": d["n"], "switch_on_time_-1..+5s": d["on"], "switch_early": d["early"],
                                "switch_late": d["late"], "never_switched": d["never"],
                                "on_time_rate": round(d["on"] / d["n"], 4), "median_delay_s": d["med"]},
        "stuck_attempts": {"n": d["nf"], "switched_anyway": d["fired"], "held": d["nf"] - d["fired"],
                           "wrong_switch_rate": round(d["fired"] / d["nf"], 4)},
    }
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
