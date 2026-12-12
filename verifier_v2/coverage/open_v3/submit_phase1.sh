#!/bin/bash
# Phase 1 OPEN v3 chain, run from a KOA login shell AFTER fetch_all.sh finished (it checks):
#   bash /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3/submit_phase1.sh
# CPU array (states + labels + depth QC) -> CPU assemble (truth labels, splits, checks, dataset/) -> GPU SigLIP-base features.
set -uo pipefail
O=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3
M=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
cd $O
bad=$(grep -L " ok " logs/fetch_task_*.log 2>/dev/null | wc -l); n=$(ls logs/fetch_task_*.log 2>/dev/null | wc -l)
(( n == 30 && bad == 0 )) || { echo "fetch incomplete ($n logs, $bad not ok): run fetch_all.sh first"; exit 1; }
A=$(sbatch --parsable run_tasks.sbatch); A=${A%%;*}
B=$(sbatch --parsable --dependency=afterok:$A assemble.sbatch); B=${B%%;*}
cd $M
G=$(sbatch --parsable --partition=gpu,kill-shared --account=uh --time=08:00:00 --dependency=afterok:$B train.sbatch extract $O/dataset/samples.parquet 2>/dev/null || \
    sbatch --parsable --partition=gpu,kill-shared --time=08:00:00 --dependency=afterok:$B train.sbatch extract $O/dataset/samples.parquet); G=${G%%;*}
echo "open_v3: states+labels array=$A assemble=$B gpu-features=$G"
squeue -u $USER -o "%.12i %.10P %.18j %.3t %.9M %R" | head -20
