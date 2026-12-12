#!/bin/bash
# Phase 1, step 3 (CPU, after run_tasks.sbatch): join, truth labels, flags, splits -> work/samples_v3.parquet (+extra),
# evidence/assemble_summary_v3.json. Then step 4 (GPU) extracts SigLIP features with model/train.sbatch extract.
#SBATCH --job-name=open-v3-asm
#SBATCH --partition=shared,kill-shared
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3/logs/slurm-asm-%j.log
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3
export OPEN_V3_EPISODES=${OPEN_V3_EPISODES:-20}
missing=0; for T in 2 3 8 11 12 17 24 25 40 41 43 45 46 47 48 49 50 51 62 64 67 70 72 82 83 86 91 95 14 33; do
  [ -s work/cand_task$T.parquet ] && ls work/depth_task${T}_*.parquet >/dev/null 2>&1 || { echo "MISSING task $T"; missing=1; }; done
(( missing == 0 )) || { echo "some tasks incomplete: resubmit run_tasks.sbatch (idempotent), then this"; exit 1; }
./run_py.sh scripts/assemble_v3.py
./run_py.sh scripts/check_v3.py
# Publish as a dataset folder (shared schema; model/common.load_samples reads dataset/samples.parquet)
mkdir -p dataset
[ -e dataset/samples.parquet ] && { echo "dataset/ exists: not overwriting"; exit 0; }
cp work/samples_v3.parquet dataset/samples.parquet; cp work/samples_extra_v3.parquet dataset/samples_extra.parquet
sha256sum dataset/*.parquet > dataset/dataset.sha256; cat dataset/dataset.sha256
