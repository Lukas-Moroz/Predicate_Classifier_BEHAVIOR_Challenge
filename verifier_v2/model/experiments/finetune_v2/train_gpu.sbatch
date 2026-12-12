#!/bin/bash
# (A) STEP 4, GPU array 0-4 = folds (tasks 2, 8, 25, 67, 70), config last4_lr1e-5, 3 epochs, logits at epochs 0-3.
# Estimate from finetune/ measurements (83.7 img/s train, 137 img/s eval): ~35-45 min per fold. Resumable (ckpt every 400 steps).
#SBATCH --job-name=ft2-train
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --array=0-4
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%A_%a.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2
cd "$EXP"; mkdir -p logs runs/main
FOLD=${SLURM_ARRAY_TASK_ID:?submit with sbatch --array}; CFG=last4_lr1e-5; BATCH=${BATCH:-32}
echo "ft2-train $CFG fold $FOLD on $(hostname) $(date -Is) job ${SLURM_JOB_ID} restart ${SLURM_RESTART_COUNT:-0}"
[[ -f cache/DONE.json ]] || { echo "no cache/DONE.json"; exit 3; }
[[ -f runs/baseline/fold$FOLD/DONE.json ]] || { echo "no baseline fold $FOLD (head init)"; exit 3; }
nvidia-smi > /dev/null 2>&1 || { echo "no GPU"; exit 4; }
RUN=$EXP/runs/main/$CFG/fold$FOLD; mkdir -p "$RUN"
if [[ -f $RUN/DONE.json ]]; then echo "already done: $RUN"; exit 0; fi
SHA=$(cat ftlib.py ft.py build_cache.py | sha256sum | cut -c1-12)
SNAP=$EXP/runs/main/code/$SHA; mkdir -p "$SNAP"; cp -n ftlib.py ft.py build_cache.py pyrun.sh "$SNAP/"
export NV=1 OMP_NUM_THREADS=4
echo "--- quick CUDA smoke (warm-up-aware, ${SMOKE_STEPS:-30} steps)"
bash pyrun.sh "$SNAP/ft.py" smoke --device cuda --amp on --config "$CFG" --fold "$FOLD" --batch "$BATCH" --steps "${SMOKE_STEPS:-30}" --eval-rows 256 \
    --workers 4 --out "$RUN/smoke-${SLURM_JOB_ID}-r${SLURM_RESTART_COUNT:-0}" || { echo "SMOKE FAILED: not training"; exit 5; }
echo "--- train"
bash pyrun.sh "$SNAP/ft.py" train --device cuda --amp on --config "$CFG" --fold "$FOLD" --batch "$BATCH" --workers 4 || exit $?
echo "done $(date -Is)"
