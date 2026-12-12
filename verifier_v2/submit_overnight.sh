#!/bin/bash
# One command to queue the overnight GPU batch (run from a KOA login shell):  bash submit_overnight.sh
# Safe to rerun only if you delete duplicates yourself: it does not check what is already queued.
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
DET=$V/grounding/detector_sets/owlv2_cfd3195b

# sub <sbatch args...>: tries gpu+kill-shared with account uh; if rejected, retries without the account flag.
sub() {
  sbatch --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --partition=gpu,kill-shared "$@" || echo "FAILED: $*"
}

cd $V/model
# 1. SigLIP features on detector crops (replace simulator boxes with a real detector)
sub --time=04:00:00 train.sbatch extract $DET/inside_v2/samples.parquet
sub --time=02:00:00 train.sbatch extract $DET/toggled_v1/samples.parquet
if [[ -s $DET/open_hard/samples.parquet ]]; then
  sub --time=05:00:00 train.sbatch extract $DET/open_hard/samples.parquet
else
  sub --time=05:00:00 --dependency=afterok:15697329 train.sbatch extract $DET/open_hard/samples.parquet
fi

# 2. Real feature extraction for the rollout footage (to score the verifier on rollouts)
cd $V/rollout_eval
sub --time=02:00:00 extract.sbatch tables/oracle_v1/samples.parquet

# 3. More trash rollouts (new instances): best chance of real "inside" moments
sub --time=05:00:00 --export=ALL,TASK=picking_up_trash,INDICES="1 2 4 5 6",RUN_TAG=sel2 $V/rollout/shadow.sbatch

squeue -u $USER -o "%.12i %.10P %.22j %.3t %.10M %R" | head -40
