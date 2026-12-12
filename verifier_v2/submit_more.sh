#!/bin/bash
# One command to queue the remaining GPU jobs (run from a KOA login shell):  bash submit_more.sh
# Does not check what is already queued. Run it once.
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
R=$V/rollout

# sub <sbatch args...>: tries gpu+kill-shared with account uh; if rejected, retries without the account flag.
sub() { sbatch --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --partition=gpu,kill-shared "$@" || echo "FAILED: $*"; }
subp() { sbatch --parsable --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --parsable --partition=gpu,kill-shared "$@"; }

# 1. rollout footage with detector crops (no simulator boxes), then features for those crops
cd $V/rollout_eval
j=$(subp detect.sbatch)
if [[ -n "$j" ]]; then sub --dependency=afterok:${j%%;*} extract.sbatch tables/detector_v1/samples.parquet; else echo "FAILED: detect.sbatch"; fi

# 2. more rollouts on unused instances (radio ends at success ~20 min each; trash ~45 min each)
sub --time=04:00:00 --export=ALL,TASK=turning_on_radio,INDICES="10 11 12 13 14 15 16 17 18 19",RUN_TAG=sel4 $R/shadow.sbatch
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="9 10 11 12 13 14",RUN_TAG=sel3 $R/shadow.sbatch
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="15 16 17 18 19",RUN_TAG=sel4 $R/shadow.sbatch

squeue -u $USER -o "%.12i %.10P %.22j %.3t %.10M %R" | head -40
