#!/usr/bin/env bash
# Like run_python.sh but also binds verifier_v2/ (read-only) so data/ and data_relational/ are visible in the container.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V="$(cd "$(dirname "$0")/.." && pwd)"
exec apptainer exec --env PYTHONNOUSERSITE=1 \
  --bind /mnt/lustre/koa/scratch/lmoroz/og/data:/mnt/lustre/koa/scratch/lmoroz/og/data:ro \
  --bind "$V:$V:ro" --bind "$V/data_state:$V/data_state" \
  /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python -B "$@"
