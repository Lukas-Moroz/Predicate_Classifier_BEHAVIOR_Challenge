#!/bin/bash
# CPU batch job for the spatial LOTO run (50 configs x 11 folds per encoder; ~35 worker-hours of CPU).
# 12 workers x 3 threads = 36 CPUs (threads=3 keeps results bitwise reproducible). Resumable: finished fits are kept,
# so a requeue/timeout just continues. Submit AFTER the three feature-extraction jobs of that encoder, with:
#   sbatch --dependency=afterok:<j1>:<j2>:<j3> loto_cpu.sbatch base      # or: so400m
# 'Illegal instruction' = a CPU node without AVX2: the job exits non-zero; resubmit (it resumes).
#SBATCH --job-name=spatial-loto
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=36
#SBATCH --mem=96G
#SBATCH --time=12:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto
mkdir -p "$EXP/logs"
cd "$EXP"
export WORKERS=${WORKERS:-12} THREADS=3
exec bash run_all.sh "${1:?encoder: base|so400m}" --no-wait
