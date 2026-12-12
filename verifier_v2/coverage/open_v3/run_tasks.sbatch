#!/bin/bash
# Phase 1, step 2 (CPU array, after fetch_all.sh): per task, extract raw state for every fetched episode, then stages
# A (labels + projected crops) + B (depth visibility QC). Idempotent/resumable. Measured: ~25 s CPU per episode.
#   cd .../coverage/open_v3 && sbatch run_tasks.sbatch
#SBATCH --job-name=open-v3
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=03:00:00
#SBATCH --requeue
#SBATCH --array=0-29%15
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3/logs/slurm-%A_%a.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
TASKS=(2 3 8 11 12 17 24 25 40 41 43 45 46 47 48 49 50 51 62 64 67 70 72 82 83 86 91 95 14 33)
T=${TASKS[$SLURM_ARRAY_TASK_ID]}
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3
export OPEN_V3_EPISODES=${OPEN_V3_EPISODES:-20}
ls raw/rawdata/task-$(printf %04d $T)/*.hdf5 | xargs -P 4 -n1 bash scripts/extract_one.sh
bash scripts/run_task.sh $T
