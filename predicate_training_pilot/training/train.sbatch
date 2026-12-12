#!/bin/bash
#SBATCH --job-name=cabinet-open-qc
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --chdir=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/predicate_training_pilot/training
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/predicate_training_pilot/training/%x-%j.log

set -euo pipefail

training="$PWD"
pilot="$(dirname "$training")"
image="${PILOT_BEHAVIOR_SIF:-/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif}"
job_id="${SLURM_JOB_ID:?Run through sbatch}"
mode="${1:-}"
smoke_args=()
case "$mode" in
    smoke)
        [[ $# == 1 ]]
        smoke_args=(--smoke)
        ;;
    full)
        [[ $# == 2 && "${2:-}" =~ ^[0-9]+$ ]] || { echo "Supply the successful CUDA smoke job ID" >&2; exit 2; }
        smoke_dir="$training/runs/qc-smoke-$2"
        [[ -f "$smoke_dir/cuda-smoke-passed" ]] || { echo "CUDA smoke has not passed for job $2" >&2; exit 1; }
        ;;
    *)
        echo "Usage: sbatch train.sbatch smoke | sbatch train.sbatch full SMOKE_JOB_ID" >&2
        exit 2
        ;;
esac
job_dir="$training/runs/qc-$mode-$job_id"

[[ -r "$image" ]]
if ! command -v apptainer >/dev/null 2>&1; then
    module load tools/Singularity/latest
fi
mkdir "$job_dir"
mkdir "$job_dir/home" "$job_dir/tmp"

sha256sum train.py data.py report.py config.json train.sbatch ../data/splits.json \
    ../data/dataset/index_qc.parquet ../data/dataset/manifest.json ../data/dataset/labels_*.npz \
    ../evidence/joint_limits.json > "$job_dir/inputs.sha256"
apptainer inspect --json "$image" > "$job_dir/image-inspect.json"
if [[ "$mode" == full ]]; then
    cmp "$job_dir/inputs.sha256" "$smoke_dir/inputs.sha256"
    cmp "$job_dir/image-inspect.json" "$smoke_dir/image-inspect.json"
fi
printf 'Job %s | %s | node %s | image %s | results %s/results\n' "$job_id" "$mode" "$(hostname)" "$image" "$job_dir"
apptainer --version
nvidia-smi --query-gpu=name,uuid,memory.total,driver_version --format=csv

container_args=(--nv --cleanenv --home "$job_dir/home" --pwd /pilot/training
    --bind "$pilot:/pilot:ro" --bind "$job_dir:/job:rw"
    --env OMNIGIBSON_HEADLESS=1 --env TMPDIR=/job/tmp --env MPLCONFIGDIR=/job/tmp/matplotlib
    --env CUBLAS_WORKSPACE_CONFIG=:4096:8)
if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then
    container_args+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES")
fi
apptainer exec "${container_args[@]}" "$image" /opt/conda/envs/behavior/bin/python -Bu /pilot/training/train.py \
    --device cuda --threads 4 --output /job/results "${smoke_args[@]}"

if [[ "$mode" == smoke ]]; then
    [[ -s "$job_dir/results/optimizer_update.json" && -s "$job_dir/results/smoke.pt" ]]
    date -u +%FT%TZ > "$job_dir/cuda-smoke-passed"
fi
