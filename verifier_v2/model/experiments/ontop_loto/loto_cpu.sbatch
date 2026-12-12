#!/bin/bash
# CPU batch job for ontop_loto (DESIGN.md): arm R (ontop_v2 only, full v3 grid, 2 folds) then arm J (v3 sources + ontop_v2,
# v3 winner config only, 11 folds), each followed by select + the pre-registered slices (analyze.py).
# Submit AFTER the ontop_v2 feature extraction (features/c52c3500f3df8d92), from a KOA login shell:
#   sbatch --dependency=afterok:<EXTRACT_JOB> loto_cpu.sbatch
# Resumable: finished (config, fold) fits are kept, so a requeue / timeout / resubmit continues.
# WORKERS (default 4) x 3 threads (3 threads keeps results bitwise reproducible); 12 CPUs, 48 GB (~5 GB per worker in arm J).
# 'Illegal instruction' = a CPU node without AVX2: the job exits non-zero; resubmit (it resumes).
# No held-out evaluation: loto_ontop.py refuses 'final'.
#SBATCH --job-name=ontop-loto
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/ontop_loto/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/ontop_loto
FEAT=$EXP/../../features/c52c3500f3df8d92
W=${WORKERS:-4}
mkdir -p "$EXP/logs"; cd "$EXP"
echo "ontop-loto on $(hostname) $(date -Is) workers=$W; avx2 flags: $(grep -c avx2 /proc/cpuinfo)"
[[ -f $FEAT/DONE.json && -f $FEAT/features.pt ]] || { echo "missing $FEAT/DONE.json or features.pt (extraction not finished)"; exit 3; }
for ARM in R J; do
  bash run.sh run --arm $ARM --workers "$W" --threads 3 || { echo "arm $ARM run failed; resubmit to resume"; exit 1; }
  bash run.sh select --arm $ARM || exit 1
  bash pyrun.sh analyze.py --arm $ARM || exit 1
done
echo "done $(date -Is). Read R/selection.md, R/slices.md, J/selection.md, J/slices.md. Held-out (task 85) only at M2."
