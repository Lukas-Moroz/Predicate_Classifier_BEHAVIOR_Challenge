#!/bin/bash
# GPU: so400m pooled embeddings for a rollout table (JPEG), for the M2-selected GC head. From rollout_eval/spatial_so400m:
#   sbatch extract_so400m.sbatch ../tables/oracle_v2/samples.parquet
# Estimate: training so400m extraction ran 94,753 rows in 9,693 s (9.8 img/s, fp32, RTX 5000, video decode); oracle_v2 has
# 127,883 visible rows -> ~3.6 h. 8 h requested; resumable chunks (--requeue on preemption; on timeout resubmit = resume).
#SBATCH --job-name=roll-so400m
#SBATCH --partition=gpu,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=08:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/spatial_so400m/logs/slurm-%x-%j.log
unset APPTAINER_BIND SINGULARITY_BIND
set -euo pipefail
H=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/spatial_so400m
JOB=${SLURM_JOB_ID:?submit with sbatch}
export SAMPLES=$(realpath "${1:?usage: sbatch extract_so400m.sbatch ../tables/<name>/samples.parquet}")
export RUN_DIR=$H/logs/runs/extract_${JOB}$([[ ${SLURM_RESTART_COUNT:-0} -gt 0 ]] && echo "_restart${SLURM_RESTART_COUNT}")
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
exec bash "$H/run_extract_so400m.sh"
