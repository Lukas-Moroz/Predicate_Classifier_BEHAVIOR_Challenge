#!/bin/bash
# STEP 1 (CPU): decode + crop + resize the 62,037 plan rows ONCE -> cache/crops_u8.npy (27.4 GB uint8). Resumable (unit markers).
# Estimate 15-40 min on 8 CPUs (decode-bound; NOT measured at scale, see CPU_VERIFY.log for the tiny run).
#SBATCH --job-name=ft-cache
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune
cd "$EXP"; mkdir -p logs
echo "ft-cache on $(hostname) $(date -Is) job ${SLURM_JOB_ID:-none}"
[[ -f plan/PLAN.json ]] || { echo "no plan/PLAN.json: run 'bash pyrun.sh ft.py plan' first"; exit 3; }
OMP_NUM_THREADS=1 bash pyrun.sh build_cache.py --workers "${WORKERS:-8}" --verify 64 || exit $?
echo "done $(date -Is)"
