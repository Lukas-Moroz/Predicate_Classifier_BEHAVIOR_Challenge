#!/bin/bash
# Usage: bash pyrun.sh script.py [args...]   -- run python inside the encoder SIF (CPU). Scratch read-only, this dir rw.
# Same container pattern as v3_joint/run.sh. OMP_NUM_THREADS=1 here; the trainer sets torch threads itself (3).
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
source "$EXP/../../../encoder/env.sh"
encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home" "$EXP/logs"
JOBTMP=$(mktemp -d /tmp/vsploto_XXXXXX)
trap 'rm -rf "$JOBTMP"' EXIT
apptainer exec --home "$EXP/home" \
    --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$EXP:$EXP:rw" \
    "${ENCODER_APPTAINER_ARGS[@]}" \
    --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=1 \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"
