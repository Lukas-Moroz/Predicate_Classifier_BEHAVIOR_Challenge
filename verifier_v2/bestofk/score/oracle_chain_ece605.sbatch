#!/bin/bash
# One-job oracle pipeline on ece605 (uh fairshare 0 => days of CPU queue): build table -> GPU features (so400m, base)
# -> score_oracle_batch.sh. Same scripts as the uh chain (build_tables_only / extract / score_oracle_batch), run in sequence.
# usage: TABLE=<name> ONLY='<substr> ...' TAG=<tag> sbatch oracle_chain_ece605.sbatch
#SBATCH --account=ece605
#SBATCH --partition=ece605
#SBATCH --gres=gpu:NV-RTX-A4000:1
#SBATCH --cpus-per-task=18
#SBATCH --mem=100G
#SBATCH --time=03:00:00
#SBATCH --job-name=bok_oraclechain
set -euo pipefail
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score
: "${TABLE:?}" "${ONLY:?}" "${TAG:?}"
echo "[$(date -u '+%F %T')] chain TABLE=$TABLE TAG=$TAG host=$(hostname) job=$SLURM_JOB_ID"
[ -e $S/tables/$TABLE ] || TABLE=$TABLE ONLY="$ONLY" bash $S/build_tables_only.sbatch
for e in so400m base; do ENC=$e DEVICE=cuda TABLE=tables/$TABLE bash $S/extract.sbatch; done
TABLE=tables/$TABLE TAG=$TAG bash $S/score_oracle_batch.sh
echo "[$(date -u '+%F %T')] chain done"
