#!/bin/bash
# run python in the project's encoder container (same as final/run_final.sh P())
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
module load tools/Singularity/latest >/dev/null 2>&1; source $V/encoder/env.sh
apptainer exec --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz "${ENCODER_APPTAINER_ARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -B "$@"
