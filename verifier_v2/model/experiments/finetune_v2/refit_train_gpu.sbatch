#!/bin/bash
# (B) STEP 2, GPU: warm-up-aware CUDA smoke (${SMOKE_STEPS:-30} steps), then the final refit: last4_lr1e-5, 1 epoch over all 62,037 plan rows
# (~1,940 steps; ~13 min at the measured 83.7 img/s). Output refit/runs/last4_lr1e-5/fold-1/{ckpt.pt (final model),DONE.json}. Resumable.
#SBATCH --job-name=ft2-refit
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2; mkdir -p logs refit/smoke
[[ -f refit/baseline/fold-1/DONE.json ]] || { echo "no refit heads (refit_head_cpu.sbatch)"; exit 3; }
nvidia-smi > /dev/null 2>&1 || { echo "no GPU"; exit 4; }
export NV=1 OMP_NUM_THREADS=4
if [[ ! -f refit/runs/last4_lr1e-5/fold-1/DONE.json ]]; then
  bash pyrun.sh refit.py smoke --device cuda --amp on --batch 32 --steps "${SMOKE_STEPS:-30}" --eval-rows 512 --workers 4 \
      --out "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/refit/smoke/${SLURM_JOB_ID}-r${SLURM_RESTART_COUNT:-0}" || { echo "SMOKE FAILED: not training"; exit 5; }
fi
bash pyrun.sh refit.py train --device cuda --amp on --batch 32 --workers 4 || exit $?
echo "REFIT_DONE $(date -Is)"
