"""Print the v1 vs v2 vs baselines comparison table (balanced accuracy [95% CI] / AUROC) from final_eval/metrics.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = json.loads((HERE / "final_eval" / "metrics.json").read_text())
ROWS = [("familiar-task test, all rows", "test_episode", "all_labeled"),
        ("familiar-task test, target only", "test_episode", "target"),
        ("held-out task, all rows", "test_heldout_task", "all_labeled"),
        ("held-out task, same-model slice", "test_heldout_task", "same_model_heldout"),
        ("held-out task, target only", "test_heldout_task", "target")]
METHODS = [("v1_mlp", "v1 MLP"), ("v1_linear", "v1 linear"), ("v2_selected", "v2 (LOTO-selected)"),
           ("zeroshot_pair_loto", "zero-shot SigLIP"), ("elapsed_time_norm_loto", "elapsed time (norm.)")]


def cell(r):
    b = r.get("bootstrap", {}).get("balanced_accuracy_ci95")
    ci = f" [{b[0]:.2f}–{b[1]:.2f}]" if b and None not in b else ""
    return f"{r['balanced_accuracy']:.3f}{ci} / {r['auroc']:.3f}"


meths = [(k, n) for k, n in METHODS if k in m["splits"]["test_episode"]["slices"]["all_labeled"]["methods"]]
print("| slice (n) | " + " | ".join(n for _, n in meths) + " |")
print("|---|" + "---|" * len(meths))
for name, sp, sl in ROWS:
    s = m["splits"][sp]["slices"][sl]
    print(f"| {name} ({s['n']}) | " + " | ".join(cell(s["methods"][k]) for k, _ in meths) + " |")
