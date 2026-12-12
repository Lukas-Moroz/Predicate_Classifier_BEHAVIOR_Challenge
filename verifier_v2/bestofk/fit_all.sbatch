#!/bin/bash
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --cpus-per-task=6
#SBATCH --mem=120G
#SBATCH --time=06:00:00
#SBATCH --requeue
#SBATCH --job-name=bestofk_fit
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/logs/%x_%j.out
# Fit the final all-demonstration classifier (fit_all.py) for one encoder. Usage: sbatch fit_all.sbatch <base|so400m>
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
C=$V/all_tasks_checkpoint_20261203
enc=$1
out=$V/bestofk/classifier_$enc
mkdir -p "$out"
source "$V/encoder/env.sh"
encoder_check
command -v apptainer >/dev/null || module load tools/Singularity/latest
apptainer exec --writable-tmpfs --bind "$V:$V:ro" --bind "$out:$out:rw" \
    "${ENCODER_APPTAINER_ARGS[@]}" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=6 \
    "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$V/bestofk/fit_all.py" \
    --features "$C/$enc/features/739106871dbcc659/features.pt" --samples "$C/pool/samples.parquet" \
    --loto "$C/$enc/loto" --out "$out" --threads 6
