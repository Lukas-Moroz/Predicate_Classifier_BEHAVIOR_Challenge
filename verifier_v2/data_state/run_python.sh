#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
exec apptainer exec --env PYTHONNOUSERSITE=1 \
  --bind /mnt/lustre/koa/scratch/lmoroz/og/data:/mnt/lustre/koa/scratch/lmoroz/og/data:ro \
  /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python -B "$@"
