#!/bin/bash
# Overnight chain: after the given shadow-rollout jobs end (any state), build a table of ALL DONE episodes, extract features
# (GPU), run the detector + detector features (GPU), and score both (CPU) -> SCORES_V3_<name>.md.  From a KOA login shell:
#   bash submit_after_rollouts.sh <rollout job id> [<id> ...]        # NAME=oracle_v2 by default; NAME=oracle_v3 bash ... to change
# Nothing here overwrites existing tables/features/scores (each step skips or refuses).
set -uo pipefail
E_=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
NAME=${NAME:-oracle_v2}
(( $# )) || { echo "usage: bash submit_after_rollouts.sh <rollout job ids...>" >&2; exit 2; }
[[ -e $E_/tables/$NAME ]] && { echo "tables/$NAME already exists; pick another NAME=" >&2; exit 2; }
DEP=$(IFS=:; echo "$*")
gpu() { sbatch --parsable --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --parsable --partition=gpu,kill-shared "$@"; }
cpu() { sbatch --parsable "$@"; }
id() { local j=${1%%;*}; [[ $j =~ ^[0-9]+$ ]] || { echo "submit failed: $2" >&2; exit 1; }; echo "$j"; }
cd "$E_"
T=$(id "$(cpu --dependency=afterany:$DEP table_cpu.sbatch "$NAME")" table)
X=$(id "$(gpu --time=04:00:00 --dependency=afterok:$T extract.sbatch "tables/$NAME/samples.parquet")" extract)
D=$(id "$(gpu --time=06:00:00 --dependency=afterok:$T --export=ALL,TABLE=$E_/tables/$NAME detect.sbatch)" detect)
DX=$(id "$(gpu --time=04:00:00 --dependency=afterok:$D extract.sbatch "tables/detector_${NAME#oracle_}/samples.parquet")" detector-extract)
S=$(id "$(cpu --dependency=afterok:$X score_cpu.sbatch "$NAME")" score)             # oracle only (detector if ready)
S2=$(id "$(cpu --dependency=afterok:$X:$DX,afterany:$S score_cpu.sbatch "$NAME")" score-detector)  # adds detector; rewrites the draft
echo "table $T -> extract $X -> score $S | detect $D -> det-extract $DX -> score+det $S2  (NAME=$NAME, after rollouts $DEP)"
echo "If detect/det-extract fail, $S2 stays pending (DependencyNeverSatisfied): scancel $S2; the oracle score $S is unaffected."
