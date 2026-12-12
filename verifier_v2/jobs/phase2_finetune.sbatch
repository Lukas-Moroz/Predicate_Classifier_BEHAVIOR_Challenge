#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 stage=$2
data=$V/data_all_v1
root=$data/finetune_base
samples=$data/samples.parquet
hash=$(sha256sum "$samples")
features=$data/base/features/${hash:0:16}/features.pt
folds=$data/base/loto/strict.json
[[ -s $features && -s $folds && -f $data/base/loto/READY ]]
mkdir -p "$root"
source "$V/encoder/env.sh"
encoder_check
command -v apptainer >/dev/null || module load tools/Singularity/latest
launch=(--writable-tmpfs)
if [[ $stage == smoke || $stage == train ]]; then
    launch+=(--nv --env "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:?missing GPU assignment}")
fi
run() {
    apptainer exec "${launch[@]}" --bind "$V:$V:ro" --bind "$root:$root:rw" \
        "${ENCODER_APPTAINER_ARGS[@]}" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=3 \
        --env CUBLAS_WORKSPACE_CONFIG=:4096:8 \
        "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$V/jobs/phase2_finetune.py" "$root" "$features" "$samples" "$folds" "$@"
}
case "$stage" in
    cache) run plan; run cache --workers 8 --verify 64 ;;
    baseline) run baseline --fold "${SLURM_ARRAY_TASK_ID:?}" ;;
    smoke)
        out=$root/smoke-${SLURM_JOB_ID:?}-${SLURM_RESTART_COUNT:-0}
        run smoke --steps 30 --fold 0 --out "$out"
        [[ -s $out/smoke_passed.json ]] ;;
    train) run train --fold "${SLURM_ARRAY_TASK_ID:?}" ;;
    strict) run strict ;;
    *) exit 2 ;;
esac
