#!/bin/bash
# STEP 3 (GPU): CUDA smoke FIRST. Checks: CUDA works in the container, cached crops reproduce the processor, the untouched tower reproduces the cached
# SigLIP embeddings (fp32 cos>=0.9999 and fp16-autocast cos>=0.995), one real optimisation step at batch 32 (finite, only the unfrozen layers move),
# measured GPU memory (abort if reserved > 14 GiB) and img/s for train and eval. Writes runs/smoke/<job>/smoke_passed.json.
# ~5-10 min. Needs the cache and baseline fold 0 (head init). On failure nothing else should be submitted.
#SBATCH --job-name=ft-smoke
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:45:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune
cd "$EXP"; mkdir -p logs runs/smoke
JOB=${SLURM_JOB_ID:?submit with sbatch}
echo "ft-smoke on $(hostname) $(date -Is) job $JOB CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
[[ -f cache/DONE.json ]] || { echo "no cache/DONE.json (run cache_cpu.sbatch)"; exit 3; }
[[ -f runs/baseline/fold0/DONE.json ]] || { echo "no runs/baseline/fold0/DONE.json (run baseline_cpu.sbatch)"; exit 3; }
nvidia-smi > "runs/smoke/nvidia-smi-$JOB.txt" 2>&1 || { echo "nvidia-smi failed: no GPU"; exit 4; }
OUT=$EXP/runs/smoke/$JOB; [[ -e $OUT ]] && OUT=$OUT-r${SLURM_RESTART_COUNT:-1}
export NV=1 OMP_NUM_THREADS=4
bash pyrun.sh ft.py smoke --device cuda --amp on --config last4_lr3e-5 --fold 0 --batch 32 --steps 30 --eval-rows 2048 --eval-batch 64 \
    --workers 4 --out "$OUT" || exit $?
echo "SMOKE_OK $OUT/smoke_passed.json"
