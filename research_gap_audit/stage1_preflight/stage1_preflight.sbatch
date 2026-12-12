#!/usr/bin/env bash
#SBATCH --job-name=b1k-stage1-preflight
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=00:30:00
#SBATCH --output=stage1-preflight-%j.log
set -euo pipefail
[[ -n "${SLURM_JOB_ID:-}" ]]
: "${STAGE1_PREFLIGHT_DIR:?Absolute directory containing run_preflight.sh}"
exec bash "$STAGE1_PREFLIGHT_DIR/run_preflight.sh" "$@"
