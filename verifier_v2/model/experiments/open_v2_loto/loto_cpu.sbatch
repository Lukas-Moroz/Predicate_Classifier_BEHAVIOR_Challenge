#!/bin/bash
# CPU batch job: waits for the open_v2 feature extraction, then runs the open_v2_loto grid (7 fits x 24 folds) and the selection.
# Submit from a KOA login shell (job 15697612 = the feature extraction; the dependency makes this start only after it succeeded):
#   cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_loto
#   sbatch --dependency=afterok:15697612 loto_cpu.sbatch
# Resumable: finished (config, fold) fits are kept, so a requeue/timeout or resubmit just continues.
# 8 workers x 3 threads = 24 CPUs (3 threads keeps results bitwise reproducible; 12 workers would need ~110 GB). Estimate ~5-6 h (see DESIGN.md).
# 'Illegal instruction' = a CPU node without AVX2: the job exits non-zero; resubmit (it resumes).
# No held-out evaluation here: loto_open_v2.py refuses 'final'.
#SBATCH --job-name=open-v2-loto
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=128G
#SBATCH --time=12:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_loto/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_loto
FEAT=$EXP/../../features/868c803f10b2c2c1
mkdir -p "$EXP/logs"; cd "$EXP"
echo "open-v2-loto on $(hostname) $(date -Is); avx2 flags: $(grep -c avx2 /proc/cpuinfo)"
[[ -f $FEAT/DONE.json && -f $FEAT/features.pt ]] || { echo "missing $FEAT/DONE.json or features.pt (extraction not finished)"; exit 3; }
bash run.sh run --workers "${WORKERS:-8}" --threads 3 || exit $?
bash run.sh select || exit $?
echo "done $(date -Is). Next: read selection.md; held-out evaluation only at M2."
