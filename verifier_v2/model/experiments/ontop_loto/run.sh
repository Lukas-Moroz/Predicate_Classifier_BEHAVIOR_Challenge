#!/bin/bash
# Usage: bash run.sh {run|select} --arm R|J [loto_ontop.py args...]  (CPU; writes only inside this directory, or --out)
# Same container pattern as v3_joint/run.sh. 'Illegal instruction' = a CPU node without AVX2: rerun (resumable).
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/ontop_loto
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
source "$EXP/../../../encoder/env.sh"
encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home" "$EXP/logs"
EXTRA_BIND=()
for a in "$@"; do [[ "${PREV:-}" == "--out" ]] && { mkdir -p "$a"; [[ "$a" == "$EXP"/* ]] || EXTRA_BIND=(--bind "$a:$a:rw"); }; PREV=$a; done
JOBTMP=$(mktemp -d /tmp/vontoploto_XXXXXX)
trap 'rm -rf "$JOBTMP"' EXIT
apptainer exec --home "$EXP/home" \
    --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$EXP:$EXP:rw" "${EXTRA_BIND[@]}" \
    "${ENCODER_APPTAINER_ARGS[@]}" \
    --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=1 \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$EXP/loto_ontop.py" "$@"
