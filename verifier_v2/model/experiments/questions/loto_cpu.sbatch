#!/bin/bash
# CPU batch job for the auxiliary-question LOTO run (arms A0, A1, A3 (+A2); 27 folds x 4 configs; see PROTOCOL.md).
# 12 workers x 3 threads = 36 CPUs (as spatial_loto/loto_cpu.sbatch). Resumable: finished fits are kept (oof_results.jsonl),
# so a requeue/timeout/resubmit just continues. At the end it runs select, compare and tracker (they skip incomplete configs).
# 'Illegal instruction' = a CPU node without AVX2: the job exits non-zero; resubmit (it resumes).
# Submit from the KOA login node:   sbatch loto_cpu.sbatch          (arms: sbatch loto_cpu.sbatch A0 A1 A3; A2 = all questions)
#SBATCH --job-name=questions-loto
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=36
#SBATCH --mem=96G
#SBATCH --time=12:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/questions/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/questions
mkdir -p "$EXP/logs"
cd "$EXP"
ARMS=("${@:-A0 A1}"); read -r -a ARMS <<< "${ARMS[*]}"
echo "$(date -Is) job ${SLURM_JOB_ID:-?} node $(hostname) arms ${ARMS[*]}"
bash run.sh run --workers 12 --threads 3 --arms "${ARMS[@]}" || { echo "run failed (exit $?); resubmit to resume"; exit 1; }
bash run.sh select --arms "${ARMS[@]}" || echo "select skipped/failed"
[ -f selection_A0.json ] && [ -f selection_A1.json ] && { bash run.sh compare; bash run.sh tracker; } || echo "compare/tracker need A0 and A1 selections"
[ -f selection_A0.json ] && [ -f selection_A3.json ] && bash run.sh compare --pair A3 A0 || echo "A3 vs A0 compare skipped"
