#!/bin/bash
# (A) STEP 1, CPU: decode + crop + resize the open_hard plan rows once -> cache/crops_u8.npy (~24.6 GB). Resumable (unit markers).
# Measured reference: finetune/ cached 62,037 crops in 14 min on 8 CPUs; open_hard has 55,755 rows / 38,405 frames / 7 videos.
#SBATCH --job-name=ft2-cache
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=03:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2
cd "$EXP"; mkdir -p logs
echo "ft2-cache on $(hostname) $(date -Is) job ${SLURM_JOB_ID:-none}"
[[ -f plan/PLAN.json ]] || OMP_NUM_THREADS=3 bash pyrun.sh ft.py plan || exit $?
OMP_NUM_THREADS=1 bash pyrun.sh build_cache.py --workers "${WORKERS:-8}" --verify 64 || exit $?
echo "done $(date -Is)"
