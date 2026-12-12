"""Read the completed expanded-OPEN runs against the fixed base benchmark."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
v = Path(__file__).resolve().parents[1]
config = "C_mlp256_do0.5_wd0.01_ep20"
ref = json.loads((v / "model/experiments/strict_threshold/open_v2/results_open_v2.json").read_text())
baseline = ref["open_v2_selected"]["predicates"]["open"]
base_folds = baseline["strict"]["per_fold"]
assert len(base_folds) == 24
print("Expanded OPEN versus existing OPEN v2 base at fixed", config)
print("Mean paired delta uses the 24 shared task IDs. Each run has its own fold rows and calibration pool.")
for encoder in ("base", "so400m"):
    run = root / encoder / "loto"
    assert (run / "READY").exists(), run
    configs = json.loads((run / "strict.json").read_text())
    match = next(row for row in configs if row["config"] == config)
    assert set(base_folds) <= set(match["folds"]), "Missing a registered OPEN v2 fold"
    deltas = [match["folds"][task]["bacc"] - scores[0] for task, scores in base_folds.items()]
    gain, wins = sum(deltas) / len(deltas), sum(delta > 0 for delta in deltas)
    verdict = "meets the rule" if gain >= .01 and wins >= 16 else "does not meet the rule"
    print(f"{encoder}: {gain:+.6f} strict bacc, {wins}/24 wins, expanded mean AUROC {match['auroc']:.4f}; {verdict}")
