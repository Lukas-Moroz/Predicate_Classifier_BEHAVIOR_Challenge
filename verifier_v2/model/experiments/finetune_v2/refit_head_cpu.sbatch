#!/bin/bash
# (B) STEP 1, CPU: refit heads on pool rows only (LP-FT init b1 on the 62,037 plan rows; frozen comparator b2all on all usable pool rows).
#SBATCH --job-name=ft2-refit-head
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2; mkdir -p logs
OMP_NUM_THREADS=3 bash pyrun.sh refit.py head --threads 3 || exit $?
echo "done $(date -Is)"
