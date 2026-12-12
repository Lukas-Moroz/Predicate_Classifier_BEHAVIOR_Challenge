#!/bin/bash
# STEP 4 (GPU, array 0-7): task id = config_index*4 + fold.  0-3: last4_lr1e-5 folds 0-3; 4-7: last4_lr3e-5 folds 0-3.
# Each task: quick CUDA smoke -> resumable fine-tune (3 epochs, logits at epochs 0-3 on the fold's test rows). Estimate 0.5-1.5 h per task
# (design estimate, see DESIGN.md; smoke measures the real img/s). Stable output dir runs/main/<config>/fold<k>: requeue/resubmit resumes
# from ckpt.pt (every 400 steps + epoch ends); a finished task exits immediately. Code is snapshotted to runs/main/code/<sha12>/.
# Memory: ~8 GB allocated at batch 32 (est.). If the smoke aborts for memory, resubmit with --export=ALL,BATCH=16 (documented deviation).
#SBATCH --job-name=ft-train
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --array=0-7
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune/logs/slurm-%x-%A_%a.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune
cd "$EXP"; mkdir -p logs runs/main
ID=${SLURM_ARRAY_TASK_ID:?submit with sbatch --array}
CONFIGS=(last4_lr1e-5 last4_lr3e-5)
CFG=${CONFIGS[$((ID / 4))]}; FOLD=$((ID % 4)); BATCH=${BATCH:-32}
echo "ft-train $CFG fold $FOLD on $(hostname) $(date -Is) job ${SLURM_JOB_ID} restart ${SLURM_RESTART_COUNT:-0} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
[[ -f cache/DONE.json ]] || { echo "no cache/DONE.json"; exit 3; }
[[ -f runs/baseline/fold$FOLD/DONE.json ]] || { echo "no baseline fold $FOLD (head init)"; exit 3; }
nvidia-smi > /dev/null 2>&1 || { echo "no GPU"; exit 4; }
RUN=$EXP/runs/main/$CFG/fold$FOLD; mkdir -p "$RUN"
if [[ -f $RUN/DONE.json ]]; then echo "already done: $RUN"; exit 0; fi
# frozen code snapshot (identical content for every task; cp -n never overwrites)
SHA=$(cat ftlib.py ft.py build_cache.py | sha256sum | cut -c1-12)
SNAP=$EXP/runs/main/code/$SHA; mkdir -p "$SNAP"; cp -n ftlib.py ft.py build_cache.py pyrun.sh "$SNAP/"
export NV=1 OMP_NUM_THREADS=4
nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,memory.total --format=csv -l 60 > "$RUN/nvidia-smi-${SLURM_JOB_ID}.csv" 2>&1 &
SMI=$!; trap 'kill $SMI 2>/dev/null' EXIT
echo "--- quick CUDA smoke"
bash pyrun.sh "$SNAP/ft.py" smoke --device cuda --amp on --config "$CFG" --fold "$FOLD" --batch "$BATCH" --steps "${SMOKE_STEPS:-6}" --eval-rows 256 \
    --workers 4 --out "$RUN/smoke-${SLURM_JOB_ID}-r${SLURM_RESTART_COUNT:-0}" || { echo "SMOKE FAILED: not training"; exit 5; }
echo "--- train"
bash pyrun.sh "$SNAP/ft.py" train --device cuda --amp on --config "$CFG" --fold "$FOLD" --batch "$BATCH" --workers 4 || exit $?
echo "done $(date -Is)"
