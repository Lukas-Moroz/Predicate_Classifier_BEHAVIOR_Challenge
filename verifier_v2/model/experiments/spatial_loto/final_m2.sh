#!/bin/bash
# Usage: bash final_m2.sh select [--tags ...]            (safe: reads saved LOTO selections only)
#        bash final_m2.sh final --i-confirm-m2 [--threads 3]   (ONE-TIME held-out evaluation; STARTED guard in final_m2.py)
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto
mkdir -p "$EXP/logs"
cmd=${1:?select|final}
if [[ $cmd == final && -e $EXP/final_m2/STARTED ]]; then echo "final_m2/STARTED exists: the held-out evaluation already ran/started. Refusing." >&2; exit 1; fi
bash "$EXP/pyrun.sh" final_m2.py "$@" 2>&1 | tee -a "$EXP/logs/final_m2_${cmd}_$(date +%Y%m%dT%H%M%S).log"
