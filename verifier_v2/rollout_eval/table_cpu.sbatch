#!/bin/bash
# CPU: build an oracle rollout table from ALL completed (DONE) episodes in rollout/runs/.  Usage (from this dir):
#   sbatch table_cpu.sbatch oracle_v2
# Requeue-safe: an existing table with manifest.json is kept (job exits 0); a partial dir (no manifest) is moved aside.
#SBATCH --job-name=roll-table
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/logs/slurm-%x-%j.log
unset APPTAINER_BIND SINGULARITY_BIND
set -euo pipefail
E_=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
NAME=${1:?usage: sbatch table_cpu.sbatch <table name, e.g. oracle_v2>}
cd "$E_"
T=tables/$NAME
if [[ -s $T/manifest.json ]]; then echo "table exists: $T (kept)"; exit 0; fi
[[ -e $T ]] && mv "$T" "$T.partial_${SLURM_JOB_ID:-x}_$(date +%s)"
echo "[$(date -u '+%F %T')] build $T host=$(hostname) job=${SLURM_JOB_ID:-none}"
bash pyrun.sh build_tables.py --out "$T"
echo "[$(date -u '+%F %T')] done"
