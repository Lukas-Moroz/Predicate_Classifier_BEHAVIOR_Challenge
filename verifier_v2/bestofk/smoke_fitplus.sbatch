#!/bin/bash
#SBATCH --partition=shared,kill-shared
#SBATCH --cpus-per-task=6
#SBATCH --mem=120G
#SBATCH --time=02:00:00
#SBATCH --job-name=fitplus_smoke
# Smoke test of fit_plus.py: existing pool only, base encoder, 2 folds. Output is a test artefact (not used).
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
source /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/encoder/env.sh
encoder_check
command -v apptainer >/dev/null || module load tools/Singularity/latest
apptainer exec --writable-tmpfs --bind "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2:/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2:ro" --bind "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/smoke_fitplus_base:/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/smoke_fitplus_base:rw" "${ENCODER_APPTAINER_ARGS[@]}" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=6 "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/fit_plus.py --source "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/all_tasks_checkpoint_20261203/base/features/739106871dbcc659/features.pt::/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/all_tasks_checkpoint_20261203/pool/samples.parquet" --loto /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/all_tasks_checkpoint_20261203/base/loto --out /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/smoke_fitplus_base --folds 2 --threads 6
