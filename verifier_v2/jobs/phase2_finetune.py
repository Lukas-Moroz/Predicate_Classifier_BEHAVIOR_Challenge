"""Run the registered finetune_v2 recipe on the base-encoder joint pool."""
import json
from pathlib import Path
import sys

import numpy as np

root, feature, samples, folds = (Path(sys.argv[i]) for i in range(1, 5))
stage = sys.argv[5]
v = Path(__file__).resolve().parents[1]
joint = json.loads(folds.read_text())
sys.path.insert(0, str(v / "model/experiments/finetune_v2"))
import ftlib as recipe

recipe.EXP = root
recipe.FEAT_TAG = feature.parent.name
recipe.N_FOLDS = len(joint["folds"])
recipe.EPOCHS = 1
original_load = recipe.load_table
original_assign = recipe.assign_folds


def load_table(need_inputs=False):
    result = original_load(f"{feature}::{samples}", need_inputs=need_inputs)
    df = result[0]
    assert not df.task_id.isin([11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96]).any()
    assert not df.split.eq("test_heldout_task").any()
    assert df.label.equals(df.label_table)
    return result


def assign_folds(df):
    assigned = original_assign(df, n_folds=recipe.N_FOLDS)
    assert list(assigned) == joint["folds"]
    return assigned


recipe.load_table = load_table
recipe.assign_folds = assign_folds
arguments = sys.argv[6:]
if stage == "cache":
    import build_cache
    sys.argv = [str(Path(build_cache.__file__)), *arguments]
    build_cache.main()
elif stage == "strict":
    import pandas as pd
    from common import auroc, balanced_accuracy, best_threshold

    subset = recipe.load_plan()[1].copy()
    df = load_table()[0]
    subset["predicate"] = df.loc[subset.row, "predicate"].to_numpy()
    y, task = subset.label.to_numpy(), subset.task_id.to_numpy()
    per_model = {}
    for tag in ("frozen", "epoch0", "epoch1"):
        logits = pd.Series(np.nan, index=subset.row)
        for fold in range(recipe.N_FOLDS):
            if tag == "frozen":
                folder = root / "runs/baseline" / f"fold{fold}"
                values = folder / "b2_logits.npy"
            else:
                folder = root / "runs/main/last4_lr1e-5" / f"fold{fold}"
                values = folder / f"logits_ep{tag[-1]}.npy"
            assert (folder / "DONE.json").is_file()
            rows = np.load(folder / "test_rows.npy")
            assert set(rows) == set(subset.loc[subset.fold == fold, "row"])
            logits.loc[rows] = np.load(values)
        scores = logits.to_numpy()
        assert np.isfinite(scores).all()
        by_predicate = {}
        for predicate in sorted(subset.predicate.unique()):
            mask = subset.predicate.eq(predicate).to_numpy()
            metrics = {}
            for t in sorted(set(task[mask])):
                test, calibration = mask & (task == t), mask & (task != t)
                if len(np.unique(y[test])) < 2 or len(np.unique(y[calibration])) < 2:
                    metrics[int(t)] = {"bacc": None, "auroc": None}
                    continue
                threshold, _ = best_threshold(y[calibration], scores[calibration])
                metrics[int(t)] = {"threshold": float(threshold),
                                  "bacc": float(balanced_accuracy(y[test], scores[test] >= threshold)),
                                  "auroc": float(auroc(y[test], scores[test]))}
            eligible = [row for row in metrics.values() if row["bacc"] is not None]
            by_predicate[predicate] = {"folds": metrics, "n_scored": len(eligible),
                                       "bacc": float(np.mean([r["bacc"] for r in eligible])) if eligible else None,
                                       "auroc": float(np.mean([r["auroc"] for r in eligible])) if eligible else None}
        per_model[tag] = by_predicate
    target = root / "strict.json"
    content = json.dumps(per_model, indent=2, sort_keys=True) + "\n"
    if target.exists():
        assert target.read_text() == content
    else:
        recipe.atomic_write_json(target, per_model)
else:
    import ft
    sys.argv = [str(Path(ft.__file__)), stage, *arguments]
    ft.main()
