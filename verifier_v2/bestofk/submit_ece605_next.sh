#!/bin/bash
# When the running ece605 job has left the queue, move still-PENDING uh rollout jobs (sorting_vegetables,
# collecting_childrens_toys) without a result json into ONE new ece605 combo job.
# usage: PREV=<ece605 job id> [DRY=1] bash submit_ece605_next.sh
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2; R=$V/rollout/runs
: "${PREV:?}"; DRY=${DRY:-0}
if [ "$DRY" != 1 ] && squeue -h -j "$PREV" 2>/dev/null | grep -q .; then echo "still queued: $PREV"; exit 1; fi
ITEMS=""; CANCEL=""
add() {  # task tag idx uhname
  local jid; jid=$(squeue -u lmoroz -h -t PD -n "$4" -o %i | head -1)
  [ -n "$jid" ] || return
  [ -f "$R/${1}_$2/json/${1}_$((301 + $3))_0.json" ] && return
  ITEMS+="$1:$2:$3 "; CANCEL+="$jid "
}
for i in $(seq 0 9); do for a in 1 2 3; do
  add sorting_vegetables att$a $i sorting_att${a}_$i
  add collecting_childrens_toys att$a $i collecting_att${a}_$i
done; done
# picking_up_toys scenes 311-320 stay on uh (2 running at a time); 60 items already fill ~24 h of ece605
n=$(echo $ITEMS | wc -w)
echo "items ($n): $ITEMS"; echo "uh jobs to cancel: $CANCEL"
[ "$DRY" = 1 ] && exit 0
[ "$n" -gt 0 ] || { echo nothing to move; exit 0; }
scancel $CANCEL
j=$(cd $V/bestofk && sbatch --parsable --time=24:00:00 --export=ALL,FEATURES=,TMO=4h,ITEMS="$ITEMS" ece605_combo.sbatch)
echo "[$(date -u '+%F %T')] ece605_combo $j FEATURES='' TMO=4h time=24h ITEMS=[$ITEMS] (moved from pending uh jobs, uh fairshare 0: $CANCEL; previous ece605 job $PREV ended)" >> $V/bestofk/ROLLOUT_SUBMISSIONS.log
echo "submitted $j"
