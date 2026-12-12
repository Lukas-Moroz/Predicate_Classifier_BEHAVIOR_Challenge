#!/bin/bash
# Usage: bash pyrun.sh [-x ENV=VAL ...] script.py [args...]  -- python inside the encoder SIF (CPU). scratch read-only, this dir rw.
# If you see "Illegal instruction" the node lacks AVX2: just rerun (lands on another node / retry).
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/strict_threshold
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
source /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/encoder/env.sh
encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home"
JOBTMP=$(mktemp -d /tmp/vcal_XXXXXX)
trap 'rm -rf "$JOBTMP"' EXIT
apptainer exec --home "$EXP/home" \
    --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$EXP:$EXP:rw" \
    "${ENCODER_APPTAINER_ARGS[@]}" \
    --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env PYTHONHASHSEED=0 --env "OMP_NUM_THREADS=${OMP_NUM_THREADS:-1}" \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"
