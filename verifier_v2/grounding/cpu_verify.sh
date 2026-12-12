#!/bin/bash
# CPU verification of the GPU job's exact code path (run_detect.sh) on the 50-row subset cpu_verify/rows/.
# Usage (dev node): bash cpu_verify.sh [TAG]      -> cpu_verify/<TAG>/{run,cache,sets}
# TAU / PAIR_RULE may be passed in the environment; otherwise make_detector_crops takes the dev-sample selection.
set -euo pipefail
G=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding
TAGV=${1:-$(date -u +%Y%m%d-%H%M%S)}
V=$G/cpu_verify/$TAGV
[[ ! -e $V ]] || { echo "exists: $V" >&2; exit 2; }
mkdir -p "$V"
export RUN_DIR=$V/run CACHE_ROOT=${CACHE_ROOT:-$V/cache} SETS_ROOT=$V/sets ROWS_DIR=$G/cpu_verify/rows DEVICE=cpu CHUNK=${CHUNK:-8}
export THREADS=${THREADS:-6} WORKERS=${WORKERS:-1} BATCH=${BATCH:-4}
bash "$G/run_detect.sh" 2>&1 | tee "$V/cpu_verify.log"
