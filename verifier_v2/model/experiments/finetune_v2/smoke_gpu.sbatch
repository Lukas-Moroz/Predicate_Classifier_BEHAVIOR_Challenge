#!/bin/bash
# (A) STEP 3, GPU: CUDA smoke FIRST (same checks as finetune/smoke_gpu.sbatch; warm-up-aware, 30 steps). Gates the training array.
#SBATCH --job-name=ft2-smoke
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:45:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2
cd "$EXP"; mkdir -p logs runs/smoke
JOB=${SLURM_JOB_ID:?submit with sbatch}
[[ -f cache/DONE.json ]] || { echo "no cache/DONE.json"; exit 3; }
[[ -f runs/baseline/fold0/DONE.json ]] || { echo "no runs/baseline/fold0/DONE.json"; exit 3; }
nvidia-smi > "runs/smoke/nvidia-smi-$JOB.txt" 2>&1 || { echo "nvidia-smi failed: no GPU"; exit 4; }
OUT=$EXP/runs/smoke/$JOB; [[ -e $OUT ]] && OUT=$OUT-r${SLURM_RESTART_COUNT:-1}
export NV=1 OMP_NUM_THREADS=4
bash pyrun.sh ft.py smoke --device cuda --amp on --config last4_lr1e-5 --fold 0 --batch 32 --steps "${SMOKE_STEPS:-30}" --eval-rows 2048 \
    --eval-batch 64 --workers 4 --out "$OUT" || exit $?
echo "SMOKE_OK $OUT/smoke_passed.json"
