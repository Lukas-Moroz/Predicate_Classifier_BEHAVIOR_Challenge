"""Rank completed LOTO models by strict mean task balanced accuracy, then AUROC."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))
from common import auroc, balanced_accuracy, best_threshold

root = Path(sys.argv[1])
index = pd.read_parquet(root / "pred_index.parquet")
assert not index.split.eq("test_heldout_task").any()
assert not index.task_id.isin([11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96]).any()
tasks = index.task_id.to_numpy()
labels = index.label.to_numpy()
records = {}
for line in (root / "oof_results.jsonl").read_text().splitlines():
    row = json.loads(line)
    records.setdefault(row["config_id"], {})[row["task_id"]] = row["oof_file"]
results = []
for config, files in records.items():
    assert set(files) == set(tasks)
    logits = np.empty(len(tasks))
    for task, file in files.items():
        logits[tasks == task] = np.load(root / "oof_preds" / file)
    assert np.isfinite(logits).all()
    valid = np.isin(labels, [0, 1])
    folds = {}
    for task in sorted(files):
        test = valid & (tasks == task)
        calibration = valid & (tasks != task)
        if len(np.unique(labels[test])) != 2:
            continue
        threshold, _ = best_threshold(labels[calibration], logits[calibration])
        folds[task] = {
            "threshold": float(threshold),
            "bacc": float(balanced_accuracy(labels[test], logits[test] >= threshold)),
            "auroc": float(auroc(labels[test], logits[test])),
        }
    assert folds
    results.append({
        "config": config,
        "bacc": float(np.mean([v["bacc"] for v in folds.values()])),
        "auroc": float(np.mean([v["auroc"] for v in folds.values()])),
        "folds": folds,
    })
assert results
results.sort(key=lambda v: (-v["bacc"], -v["auroc"], v["config"]))
temp = root / "strict.json.tmp"
temp.write_text(json.dumps(results, indent=2) + "\n")
temp.replace(root / "strict.json")
