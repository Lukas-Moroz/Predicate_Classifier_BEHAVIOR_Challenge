#!/bin/bash
# Run once ece605 job 15788279 (lunch_multi) has left the queue (QOS singlejob: MaxSubmitPU=1).
# Moves every not-yet-started rollout item from the uh GPU queue to one ece605 combo job:
# an item is moved only if its uh array element is still PENDING (it is cancelled first) and no result json exists.
set -u
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
R=$V/rollout/runs
LOG=$V/bestofk/ROLLOUT_SUBMISSIONS.log
squeue -h -j 15788279 2>/dev/null | grep -q . && { echo "15788279 still queued"; exit 1; }
declare -a MAP=(
  "preparing_lunch_box:att1:0:15783765_0" "preparing_lunch_box:att1:1:15785528_1"
  "preparing_lunch_box:att1:8:15787943_8" "preparing_lunch_box:att1:9:15788304_9"
  "preparing_lunch_box:att2:2:15783766_2")
for i in 0 1 2 3 4 5 6 7 8 9; do
  MAP+=("picking_up_toys:att1:$i:15783769_$i" "picking_up_toys:att2:$i:15783770_$i" "picking_up_toys:att3:$i:15783771_$i")
done
ITEMS=""; CANCEL=""
for m in "${MAP[@]}"; do
  IFS=: read -r task tag idx job <<< "$m"
  [ -f "$R/${task}_${tag}/json/${task}_$((301 + idx))_0.json" ] && continue
  st=$(squeue -h -j "$job" -o %T 2>/dev/null)
  [ "$st" = PENDING ] || continue
  ITEMS+="$task:$tag:$idx "; CANCEL+="$job "
done
[ -n "$ITEMS" ] || { echo "nothing to move"; exit 0; }
[ "${DRY:-0}" = 1 ] && { echo "DRY items: $ITEMS"; echo "DRY cancel: $CANCEL"; exit 0; }
scancel $CANCEL
jid=$(cd $V/bestofk && FEATURES="" ITEMS="$ITEMS" sbatch --parsable --export=ALL \
      --output=$V/rollout/logs/slurm_combo_%j.out ece605_combo.sbatch) || { echo "sbatch FAILED after cancelling: $CANCEL"; exit 2; }
echo "[$(date -u '+%F %T')] ece605_combo $jid FEATURES='' ITEMS=[$ITEMS] (cancelled uh elements: $CANCEL)" | tee -a "$LOG"
