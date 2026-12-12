#!/bin/bash
# Overnight fill (~8 h of GPU work). Run once from a KOA login shell:  bash submit_night.sh
# Repeat rollouts on already-used instances (policy is stochastic; radio success ~30-50%) to get more real positives.
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2; R=$V/rollout
sub() { sbatch --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --partition=gpu,kill-shared "$@" || echo "FAILED: $*"; }
sub --time=04:00:00 --export=ALL,TASK=turning_on_radio,INDICES="0 1 2 3 4 5 6 7 8 9",RUN_TAG=sel5 $R/shadow.sbatch
sub --time=04:00:00 --export=ALL,TASK=turning_on_radio,INDICES="10 11 12 13 14 15 16 17 18 19",RUN_TAG=sel6 $R/shadow.sbatch
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="0 1 2 3 4",RUN_TAG=sel5 $R/shadow.sbatch
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="5 6 7 8 9",RUN_TAG=sel6 $R/shadow.sbatch
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="10 11 12 13 14",RUN_TAG=sel7 $R/shadow.sbatch
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="15 16 17 18 19",RUN_TAG=sel8 $R/shadow.sbatch
squeue -u $USER -o "%.10i %.9P %.18j %.3t %.9M %R" | head -40
