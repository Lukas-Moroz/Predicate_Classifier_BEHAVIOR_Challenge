#!/bin/bash
#SBATCH --job-name=siglip-open-v1
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --output=%x-%j.log

set -euo pipefail
experiment="$PWD"
pilot="$(cd ../.. && pwd)"
image="${PILOT_BEHAVIOR_SIF:-/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif}"
job_id="${SLURM_JOB_ID:?Run through sbatch}"
mode="${1:-}"
[[ -n "${2:-}" ]] || { echo 'Supply the local SigLIP snapshot path' >&2; exit 2; }
snapshot="$(realpath "$2")"
[[ -r "$snapshot/config.json" && -r "$snapshot/preprocessor_config.json" ]]
compgen -G "$snapshot/model*.safetensors" >/dev/null
[[ -r "$image" && -s dataset/manifest.json && -s dataset/frames.parquet ]]

# Bind HF cache blobs alongside the revision directory so relative weight symlinks resolve.
model_root="$snapshot"
if [[ "$(basename "$(dirname "$snapshot")")" == snapshots ]]; then
    model_root="$(dirname "$(dirname "$snapshot")")"
fi

case "$mode" in
    smoke)
        [[ $# == 2 ]]
        mode_args=(--smoke)
        ;;
    full)
        [[ $# == 3 && "${3:-}" =~ ^[0-9]+$ ]]
        smoke_dir="$experiment/runs/smoke-$3"
        [[ -s "$smoke_dir/results/cuda-smoke-passed.json" ]]
        mode_args=(--smoke-record "/pilot/experiments/siglip_open_v1/runs/smoke-$3/results/cuda-smoke-passed.json")
        ;;
    *) echo 'Usage: sbatch train.sbatch smoke SNAPSHOT | sbatch train.sbatch full SNAPSHOT SMOKE_JOB_ID' >&2; exit 2 ;;
esac

if ! command -v apptainer >/dev/null 2>&1; then
    module load tools/Singularity/latest
fi
mkdir -p runs
job_dir="$experiment/runs/$mode-$job_id"
mkdir "$job_dir"
mkdir "$job_dir/home" "$job_dir/tmp"
sha256sum dataset.py evaluate.py train.py train.sbatch config.json dataset/manifest.json dataset/frames.parquet \
    ../../scripts/{build_dataset,depth_geometry_check,phase_baselines}.py \
    ../../training/{data,report}.py ../../evidence/design_audit/phase_baselines.json \
    ../../training/runs/qc-cpu-verification.FNN4wQ/evaluation/{validation,test}_predictions.csv \
    > "$job_dir/inputs.sha256"
apptainer inspect --json "$image" > "$job_dir/image-inspect.json"
stat -c '%s %Y' "$image" > "$job_dir/image-stat.txt"
git -C "$experiment" rev-parse HEAD > "$job_dir/git-head.txt"
if [[ "$mode" == full ]]; then
    for name in inputs.sha256 image-inspect.json image-stat.txt git-head.txt; do
        cmp "$job_dir/$name" "$smoke_dir/$name"
    done
fi
printf 'Job %s | %s | node %s | SIF %s | snapshot %s\n' "$job_id" "$mode" "$(hostname)" "$image" "$snapshot"
apptainer --version
nvidia-smi --query-gpu=name,uuid,memory.total,driver_version --format=csv

container_args=(--nv --cleanenv --home "$job_dir/home" --pwd /pilot/experiments/siglip_open_v1
    --bind "$pilot:/pilot:ro" --bind "$job_dir:/job:rw" --bind "$model_root:$model_root:ro"
    --env PYTHONNOUSERSITE=1 --env OMNIGIBSON_HEADLESS=1 --env TMPDIR=/job/tmp --env MPLCONFIGDIR=/job/tmp/matplotlib
    --env HF_HOME=/job/home/.cache/huggingface --env HF_HUB_OFFLINE=1 --env TRANSFORMERS_OFFLINE=1
    --env CUBLAS_WORKSPACE_CONFIG=:4096:8)
if [[ -n ${PILOT_TRANSFORMERS_SITE:-} ]]; then
    deps="$(realpath "$PILOT_TRANSFORMERS_SITE")"
    [[ -d "$deps/transformers" ]]
    printf '%s\n' "$deps" > "$job_dir/transformers-site.txt"
    # Layer only the three required packages over the SIF, keeping its GPU stack intact.
    mkdir "$job_dir/deps"
    for package in transformers huggingface_hub tokenizers; do
        [[ -d "$deps/$package" ]]
        ln -s "/siglip-deps/$package" "$job_dir/deps/$package"
        for dist in "$deps/$package"-*.dist-info; do
            [[ -d "$dist" ]]
            name="${dist##*/}"
            ln -s "/siglip-deps/$name" "$job_dir/deps/$name"
        done
    done
    container_args+=(--bind "$deps:/siglip-deps:ro" --env PYTHONPATH=/job/deps)
fi
if [[ "$mode" == full ]]; then
    if [[ -e "$job_dir/transformers-site.txt" || -e "$smoke_dir/transformers-site.txt" ]]; then
        cmp "$job_dir/transformers-site.txt" "$smoke_dir/transformers-site.txt"
    fi
fi
if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then
    container_args+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES")
fi
set -x
apptainer exec "${container_args[@]}" "$image" /opt/conda/envs/behavior/bin/python -Bu train.py \
    dataset "$snapshot" /job/results "${mode_args[@]}"
