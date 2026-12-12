#!/usr/bin/env bash
# Container python. verifier_v2/ read-only, data_open_v2/ writable, HF token dir read-only.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
exec apptainer exec --writable-tmpfs --env PYTHONNOUSERSITE=1 --pwd "$V/overnight/open_v3" \
  --bind /mnt/lustre/koa/scratch/lmoroz/og/data:/mnt/lustre/koa/scratch/lmoroz/og/data:ro \
  --bind "$V:$V:ro" --bind "$V/overnight/open_v3:$V/overnight/open_v3" --bind "$HOME/.cache/huggingface:$HOME/.cache/huggingface:ro" \
  /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python -B "$@"
