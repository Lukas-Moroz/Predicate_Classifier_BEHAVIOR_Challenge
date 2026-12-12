#!/bin/bash
# Slurm array: one NEW task per array element (stages A+B of the OPEN v2 build). Submit from a KOA login shell:
#   cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/data_open_v2
#   sbatch run_tasks.sbatch
# Array index i -> task list below (index 0..21). Re-submitting is safe (finished stages are skipped).
#SBATCH --job-name=open-v2
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=04:00:00
#SBATCH --array=0-21%11
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/data_open_v2/logs/slurm-%A_%a.log
TASKS=(3 40 49 51 12 17 41 43 45 46 47 48 24 50 62 64 82 83 86 72 91 95)
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/data_open_v2
bash scripts/run_task.sh ${TASKS[$SLURM_ARRAY_TASK_ID]}
