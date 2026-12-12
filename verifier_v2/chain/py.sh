#!/bin/bash
# Reviewer helper: run a Python script that lives in $REVIEW_DIR inside the container (data read-only).
#   bash py.sh $REVIEW_DIR/analysis.py [args]
set -euo pipefail
: "${REVIEW_DIR:?REVIEW_DIR not set}"
V2_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
source "$V2_DIR/encoder/env.sh" >/dev/null
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
script=$(realpath "${1:?script}"); shift
[[ $script == "$REVIEW_DIR"/* ]] || { echo "py.sh only runs scripts inside $REVIEW_DIR" >&2; exit 2; }
NV=(); nvidia-smi -L >/dev/null 2>&1 && NV=(--nv)
mkdir -p "$REVIEW_DIR/home"
apptainer exec "${NV[@]}" --home "$REVIEW_DIR/home" \
    --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz:ro \
    --bind "$REVIEW_DIR:$REVIEW_DIR:rw" "${ENCODER_APPTAINER_ARGS[@]}" --pwd "$REVIEW_DIR" \
    "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$script" "$@"
