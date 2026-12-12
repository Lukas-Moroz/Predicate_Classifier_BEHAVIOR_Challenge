#!/usr/bin/env bash
# Container python. verifier_v2/ read-only, data_open_v2/ writable, HF token dir read-only.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V="$(cd "$(dirname "$0")/../.." && pwd)"
exec apptainer exec --env PYTHONNOUSERSITE=1 --env HOME=$HOME \
  --bind /mnt/lustre/koa/scratch/lmoroz/og/data:/mnt/lustre/koa/scratch/lmoroz/og/data:ro \
  --bind "$V:$V:ro" --bind "$V/coverage/open_ext:$V/coverage/open_ext" --bind "$HOME/.cache/huggingface:$HOME/.cache/huggingface:ro" \
  /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python -B "$@"
