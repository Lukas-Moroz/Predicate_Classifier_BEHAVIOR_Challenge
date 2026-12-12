#!/bin/bash
# Usage: bash run.sh {run|select|final} [loto.py args...]   (CPU; writes only inside this directory)
# Same container pattern as model/run_pipeline.sh: scratch read-only, this experiment dir read-write.
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/v2_loto
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
source "$EXP/../../../encoder/env.sh"
encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home" "$EXP/logs"
JOBTMP=$(mktemp -d /tmp/vv2loto_XXXXXX)
trap 'rm -rf "$JOBTMP"' EXIT
apptainer exec --home "$EXP/home" \
    --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$EXP:$EXP:rw" \
    "${ENCODER_APPTAINER_ARGS[@]}" \
    --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=1 \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$EXP/loto.py" "$@"
