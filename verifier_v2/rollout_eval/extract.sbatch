#!/bin/bash
# GPU SigLIP feature extraction for a rollout table (JPEG). From this dir on a KOA login node:
#   sbatch extract.sbatch tables/oracle_v1/samples.parquet
#   sbatch extract.sbatch tables/detector_v1/samples.parquet        # after detect.sbatch
#   sbatch --export=ALL,EXTRA=--include-not-visible extract.sbatch tables/oracle_v1/samples.parquet   # also embed not_visible rows
# ~12k visible rows (oracle table at the time of writing): SigLIP-base fp32, estimated 0.1-0.3 h on an RTX 5000 (UNMEASURED).
#SBATCH --job-name=roll-extract
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/logs/slurm-%x-%j.log
unset APPTAINER_BIND SINGULARITY_BIND
set -euo pipefail
E_=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
JOB=${SLURM_JOB_ID:?submit with sbatch}
export SAMPLES=$(realpath "${1:?usage: sbatch extract.sbatch tables/<name>/samples.parquet}")
export RUN_DIR=$E_/logs/runs/extract_${JOB}$([[ ${SLURM_RESTART_COUNT:-0} -gt 0 ]] && echo "_restart${SLURM_RESTART_COUNT}")
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
exec bash "$E_/run_extract.sh"
