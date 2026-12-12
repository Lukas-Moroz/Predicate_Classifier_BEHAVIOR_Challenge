#!/bin/bash
# PLUMBING ONLY on the *_sub40 dirs (40 rows each, degenerate folds): load, align, fit, OOF, select, compare, M2 select/final(masked).
# Writes runs_smoke/, compare_smoke/, final_m2_smoke*/ and logs/smoke_*.log. Numbers are meaningless.
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto
cd "$EXP"; mkdir -p logs
exec > >(tee -a logs/smoke_$(date +%Y%m%dT%H%M%S).log) 2>&1
for T in siglip-base-p16-384 siglip-so400m-p14-384; do
  bash pyrun.sh smoke_test.py $T
  bash pyrun.sh loto_spatial.py run --tag $T --suffix _sub40 --smoke --workers 4 --threads 2
  bash pyrun.sh loto_spatial.py run --tag $T --suffix _sub40 --smoke --workers 4 --threads 2 | tail -2   # resume: nothing to do
  bash pyrun.sh loto_spatial.py select --tag $T --suffix _sub40 --smoke | head -12
done
bash pyrun.sh compare.py --tags siglip-base-p16-384 siglip-so400m-p14-384 --runs-dir runs_smoke --suffix _sub40 --out compare_smoke --smoke | head -20
ST=$(date +%Y%m%dT%H%M%S)
bash pyrun.sh final_m2.py select --smoke --out final_m2_smoke_$ST
bash pyrun.sh final_m2.py final --smoke --bootstrap 20 --out final_m2_smoke_$ST
echo "SMOKE DONE (plumbing only)"
