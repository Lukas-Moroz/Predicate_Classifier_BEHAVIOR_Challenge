#!/bin/bash
# (A) STEP 2, CPU array 0-4 = folds (tasks 2, 8, 25, 67, 70): frozen v3_joint winner A_mlp256_do0.5_wd0.01_ep20 on the cached open_hard features.
# b1 (= LP-FT head init) and b2 use the same rows here (stride 1), so b1 == b2 up to nothing; both are kept for code identity. Resumable.
#SBATCH --job-name=ft2-baseline
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --mem=24G
#SBATCH --time=03:00:00
#SBATCH --array=0-4
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%A_%a.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2
cd "$EXP"; mkdir -p logs runs
FOLD=${SLURM_ARRAY_TASK_ID:?submit with sbatch --array}
echo "ft2-baseline fold $FOLD on $(hostname) $(date -Is)"
for i in $(seq 1 60); do [[ -f plan/PLAN.json ]] && break; sleep 30; done
[[ -f plan/PLAN.json ]] || { echo "no plan/PLAN.json (the cache job writes it)"; exit 3; }
OMP_NUM_THREADS=3 bash pyrun.sh ft.py baseline --fold "$FOLD" --threads 3 || exit $?   # 'Illegal instruction' = node without AVX2: resubmit
echo "done $(date -Is)"
