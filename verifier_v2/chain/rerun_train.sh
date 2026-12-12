#!/bin/bash
# Reviewer helper: re-train + re-evaluate heads on THIS round's cached features with the current model/ code.
# Output goes to $REVIEW_DIR/rerun_<time>/ . At most 6 reruns per review.
set -euo pipefail
: "${RUN_DIR:?}" "${REVIEW_DIR:?}" "${MODEL_DIR:?}"
FD=$(grep '^FEATURE_DIR=' "$RUN_DIR/run_args.txt" | tail -1 | cut -d= -f2-)
SAMPLES=$(grep '^SAMPLES=' "$RUN_DIR/run_args.txt" | tail -1 | cut -d= -f2-)
[[ -s "$FD/DONE.json" ]] || { echo "features incomplete: $FD" >&2; exit 2; }
n=$(find "$REVIEW_DIR" -maxdepth 1 -name 'rerun_*' -type d | wc -l)
(( n < 6 )) || { echo "rerun limit (6) reached" >&2; exit 3; }
DEVICE=cpu; nvidia-smi -L >/dev/null 2>&1 && DEVICE=cuda
export RUN_DIR="$REVIEW_DIR/rerun_$(date +%H%M%S)" FEATURE_DIR="$FD" SAMPLES DEVICE SUBSET=0
exec bash "$MODEL_DIR/run_pipeline.sh" train
