#!/bin/bash
# Usage: bash run.sh {build|test|train|select|tracker|...} [args]   (CPU; writes only inside this directory)
# Same container pattern as ../v3_joint/run.sh: scratch read-only, this experiment dir read-write.
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/questions
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
SCRIPT=$1; shift
case "$SCRIPT" in build) PY=build_questions.py;; build_q6) PY=build_q6.py;; test) PY=test_questions.py;; tracker) PY=tracker_q.py;; *) PY=loto_q.py; set -- "$SCRIPT" "$@";; esac
source "$EXP/../../../encoder/env.sh"
encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home" "$EXP/logs"
JOBTMP=$(mktemp -d /tmp/vq_XXXXXX)
trap 'rm -rf "$JOBTMP"' EXIT
echo "$(date -Is) bash run.sh $SCRIPT $* (-> $PY)" >> "$EXP/logs/commands.log"
apptainer exec --home "$EXP/home" \
    --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$EXP:$EXP:rw" \
    "${ENCODER_APPTAINER_ARGS[@]}" \
    --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=1 \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$EXP/$PY" "$@"
