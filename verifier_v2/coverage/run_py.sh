#!/usr/bin/env bash
# Container python: scratch read-only, coverage/ writable, HF token read-only.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
C="$(cd "$(dirname "$0")" && pwd)"
exec apptainer exec --env PYTHONNOUSERSITE=1 \
  --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz:ro --bind "$C:$C" \
  --bind "$HOME/.cache/huggingface:$HOME/.cache/huggingface:ro" \
  /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python -B "$@"
