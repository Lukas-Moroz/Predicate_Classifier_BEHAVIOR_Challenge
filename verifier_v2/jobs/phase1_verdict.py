"""Publish the registered paired OPEN v2 encoder-size verdict."""
import json
import os
import sys
from pathlib import Path

source, destination = map(Path, sys.argv[1:])
report = json.loads(source.read_text())
config = "C_mlp256_do0.5_wd0.01_ep20"
folds = report["folds"]
assert len(set(folds)) == len(folds) == 24
comparison = report["configs"][config]
for encoder in ("base", "so400m"):
    assert {int(task) for task in comparison[encoder]["per_fold_strict"]} == set(folds)
paired = comparison["paired"]
delta = paired["delta_strict_bacc"]
ahead = paired["so400m_better_folds_bacc"]
auroc = paired["delta_auroc"]
verdict = "so400m helps" if delta >= 0.01 and ahead >= 16 else "no evidence that encoder size helps on open_v2"
base, larger = comparison["base"], comparison["so400m"]
result = (
    "# OPEN v2 so400m · verdict\n\n"
    f"**{verdict.capitalize()}.** On `{config}`, the mean paired strict balanced accuracy gain was "
    f"{delta:+.6f}. so400m was strictly ahead in {ahead}/24 folds. The paired AUROC delta was {auroc:+.6f}.\n\n"
    "| Encoder | Strict balanced accuracy | Mean fold AUROC |\n|---|---:|---:|\n"
    f"| base | {base['strict_bacc']:.4f} | {base['auroc']:.4f} |\n"
    f"| so400m | {larger['strict_bacc']:.4f} | {larger['auroc']:.4f} |\n\n"
    "The registered rule requires a gain of at least .010 and at least 16 wins in 24 folds, "
    "using the fixed base-selected configuration. Each strict threshold is calibrated on the other folds. "
    "[Registered design](../model/experiments/open_v2_so400m/DESIGN.md) · "
    f"[Paired report]({os.path.relpath(source, destination.parent)})\n"
)
if destination.exists():
    current = destination.read_text()
    if current == result:
        print(result)
        sys.exit(0)
    if not current.startswith("# OPEN v2 so400m · verdict pending"):
        raise FileExistsError(destination)
temporary = destination.with_suffix(".md.tmp")
with temporary.open("x") as handle:
    handle.write(result)
temporary.replace(destination)
print(result)
