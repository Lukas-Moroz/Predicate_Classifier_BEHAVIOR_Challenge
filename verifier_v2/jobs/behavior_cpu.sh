#!/usr/bin/env bash
# Run the installed behavior environment with workspace inputs read-only and one writable output root.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
workspace=$(cd "$(dirname "$0")/.." && pwd -P)
output=$(realpath -e "$1")
shift
assets=/mnt/lustre/koa/scratch/lmoroz/og/data
image=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
usd=/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311
command -v apptainer >/dev/null || module load tools/Singularity/latest
exec apptainer exec --writable-tmpfs --env PYTHONNOUSERSITE=1 --env "LD_LIBRARY_PATH=$usd/bin:/opt/conda/envs/behavior/lib" \
    --bind "$workspace:$workspace:ro" --bind "$output:$output:rw" --bind "$assets:$assets:ro" \
    "$image" /opt/conda/envs/behavior/bin/python -Bu "$@"
