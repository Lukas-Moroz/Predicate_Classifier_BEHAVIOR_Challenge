#!/bin/bash
# CPU/GPU python in the verified SIF + offline encoder overlay.  Usage: bash pyrun.sh script.py [args]
# Set NV=1 to add --nv (GPU).  Extra rw binds: BIND_RW="/a /b".
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
source "$EXP/../../../encoder/env.sh"
encoder_check || exit 2
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
mkdir -p "$EXP/home" "$EXP/logs"
JOBTMP=$(mktemp -d /tmp/vft_XXXXXX); trap 'rm -rf "$JOBTMP"' EXIT
NVARG=(); [[ ${NV:-0} == 1 ]] && NVARG=(--nv)
RW=(--bind "$EXP:$EXP:rw"); for b in ${BIND_RW:-}; do RW+=(--bind "$b:$b:rw"); done
CV=(); [[ -n ${CUDA_VISIBLE_DEVICES:-} ]] && CV=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES")
apptainer exec "${NVARG[@]}" --home "$EXP/home" --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" "${RW[@]}" \
    "${ENCODER_APPTAINER_ARGS[@]}" --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" \
    --env PYTHONHASHSEED=0 --env "FT_EXP=$EXP" --env "OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}" --env CUBLAS_WORKSPACE_CONFIG=:4096:8 "${CV[@]}" \
    --pwd "$EXP" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"
