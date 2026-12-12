#!/bin/bash
# STEP 2 (CPU, array 0-3 = folds): frozen v3_joint winner A_mlp256_do0.5_wd0.01_ep20 on cached features.
#   b1 = trained on the fold's SUBSET training rows (also the LP-FT head init), b2 = trained on ALL usable training rows (primary baseline).
# 3 torch threads = loto_v3's bitwise-reproducible setting. Estimate (scaled from open_v2_loto/DESIGN.md): b1 ~6-10 min, b2 ~20-35 min per fold.
# Independent of the cache job. Resumable per (fold, b1/b2).
#SBATCH --job-name=ft-baseline
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --mem=24G
#SBATCH --time=04:00:00
#SBATCH --array=0-3
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune/logs/slurm-%x-%A_%a.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune
cd "$EXP"; mkdir -p logs runs
FOLD=${SLURM_ARRAY_TASK_ID:?submit with sbatch --array}
echo "ft-baseline fold $FOLD on $(hostname) $(date -Is); avx2 flags: $(grep -c avx2 /proc/cpuinfo)"
[[ -f plan/PLAN.json ]] || { echo "no plan/PLAN.json"; exit 3; }
OMP_NUM_THREADS=3 bash pyrun.sh ft.py baseline --fold "$FOLD" --threads 3 || exit $?   # 'Illegal instruction' = node without AVX2: resubmit
echo "done $(date -Is)"
