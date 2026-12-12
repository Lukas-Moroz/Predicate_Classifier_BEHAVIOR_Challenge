#!/usr/bin/env bash
# Container python (behavior.sif, CPU). verifier_v2/ read-only; held_replay/ writable.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
H="$(cd "$(dirname "$0")" && pwd)"; V="$(cd "$H/../.." && pwd)"
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
exec apptainer exec --env PYTHONNOUSERSITE=1 --env HOME=$HOME \
  --bind "$V:$V:ro" --bind "$H:$H" \
  /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python -B "$@"
