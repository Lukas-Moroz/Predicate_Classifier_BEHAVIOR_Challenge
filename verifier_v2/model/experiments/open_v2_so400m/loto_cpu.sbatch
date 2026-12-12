#!/bin/bash
# open_v2_so400m LOTO: same 7-fit grid x 24 folds as open_v2_loto, so400m features (1152-d => inputs 1.5x the base run).
# Base run OOMed at 4 workers/64G and finished at 3 workers/120G; here WORKERS=2 (default), 120G, 36 h. Resumable.
# 'Illegal instruction' = CPU without AVX2: resubmit (it resumes). No held-out evaluation (script refuses 'final').
#SBATCH --job-name=ov2-so400m-loto
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=6
#SBATCH --mem=120G
#SBATCH --time=1-12:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_so400m/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_so400m
FEAT=$EXP/features/868c803f10b2c2c1
mkdir -p "$EXP/logs"; cd "$EXP"
echo "ov2-so400m-loto on $(hostname) $(date -Is); avx2 flags: $(grep -c avx2 /proc/cpuinfo)"
[[ -f $FEAT/DONE.json && -f $FEAT/features.pt ]] || { echo "missing $FEAT/DONE.json (extraction not finished)"; exit 3; }
bash run.sh run --workers "${WORKERS:-2}" --threads 3 || exit $?
bash run.sh select || exit $?
bash pyrun.sh report.py || exit $?
echo "done $(date -Is). Read REPORT.md and selection.md."
