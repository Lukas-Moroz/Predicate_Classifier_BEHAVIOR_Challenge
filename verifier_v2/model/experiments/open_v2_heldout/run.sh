#!/bin/bash
# Usage: bash run.sh {fit|verify-pool|final} [--i-confirm-heldout] (CPU, encoder container)
# Same container pattern as v3_joint/run.sh. 'Illegal instruction' = a CPU node without AVX2: rerun (resumable).
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_heldout
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
source "$EXP/../../../encoder/env.sh"
encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home" "$EXP/logs"
EXTRA_BIND=()
for a in "$@"; do [[ "${PREV:-}" == "--out" ]] && EXTRA_BIND=(--bind "$a:$a:rw"); PREV=$a; done
JOBTMP=$(mktemp -d /tmp/vov2held_XXXXXX)
trap 'rm -rf "$JOBTMP"' EXIT
apptainer exec --home "$EXP/home" \
    --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$EXP:$EXP:rw" "${EXTRA_BIND[@]}" \
    "${ENCODER_APPTAINER_ARGS[@]}" \
    --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=3 \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$EXP/eval_heldout.py" "$@"
