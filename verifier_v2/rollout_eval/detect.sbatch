#!/bin/bash
# GPU detector pass over a rollout table -> detector-crop table. Usage (KOA login node, from this dir):
#   sbatch detect.sbatch                       # TABLE defaults to tables/oracle_v1
#   sbatch --export=ALL,TABLE=tables/oracle_v2 detect.sbatch
# Resumable (cache chunks); resubmit the same command after preemption. ~13k head frames; OWLv2-B/16 at an UNMEASURED 5-10 frames/s.
#SBATCH --job-name=roll-detect
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/logs/slurm-%x-%j.log
unset APPTAINER_BIND SINGULARITY_BIND
set -euo pipefail
E_=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
JOB=${SLURM_JOB_ID:?submit with sbatch}
export RUN_DIR=$E_/logs/runs/detect_${JOB}$([[ ${SLURM_RESTART_COUNT:-0} -gt 0 ]] && echo "_restart${SLURM_RESTART_COUNT}")
export DEVICE=cuda TABLE=${TABLE:-$E_/tables/oracle_v1}
exec bash "$E_/run_detector.sh"
