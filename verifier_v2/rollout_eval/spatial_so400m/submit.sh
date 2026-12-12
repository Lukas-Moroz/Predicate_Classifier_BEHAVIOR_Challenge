#!/bin/bash
# Score the real rollouts with the M2-selected so400m GC head. From a KOA login shell:
#   bash /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/spatial_so400m/submit.sh [table name, default oracle_v2]
# GPU extraction (~3.6 h est., 8 h requested) -> CPU scoring + paired report (afterok).
H=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/spatial_so400m
NAME=${1:-oracle_v2}
cd "$H" || exit 1
X=$(sbatch --parsable --account=uh extract_so400m.sbatch ../tables/$NAME/samples.parquet 2>/dev/null || sbatch --parsable extract_so400m.sbatch ../tables/$NAME/samples.parquet)
X=${X%%;*}; [[ -n $X ]] || { echo "FAILED: extract"; exit 1; }
S=$(sbatch --parsable --dependency=afterok:$X score_so400m.sbatch "$NAME"); S=${S%%;*}
echo "so400m extract: $X   score: ${S:-FAILED}"
