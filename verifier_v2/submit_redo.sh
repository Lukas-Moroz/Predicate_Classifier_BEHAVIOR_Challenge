#!/bin/bash
# Redo after the 2026-12-01 09:07 render failures ("cannot render RGB (no_render_device)" on gn-16-18/26/30-00).
# Run once from a KOA login shell:  bash submit_redo.sh
# FIRST, if still pending (DependencyNeverSatisfied): scancel 15706476 15706478
#   (old detector-extract / detector-score; detector job 15706475 hit its 4 h limit at chunk 166/224).
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2; R=$V/rollout; E_=$V/rollout_eval
EX=--exclude=gn-16-18-00,gn-16-26-00,gn-16-30-00
sub() { sbatch --parsable --partition=gpu,kill-shared --account=uh $EX "$@" 2>/dev/null || sbatch --parsable --partition=gpu,kill-shared $EX "$@" || echo "FAILED: $*"; }

# 1. Missing rollout instances. Same RUN_TAG + original INDICES: run_shadow.sh skips DONE episodes, so only these run:
#    radio sel4 313 314 317-320 | radio sel5 305-310 | radio sel6 311-320 (none done) | trash sel3 313-315 | trash sel4 319 320
ids=()
ids+=($(sub --time=04:00:00 --export=ALL,TASK=turning_on_radio,INDICES="10 11 12 13 14 15 16 17 18 19",RUN_TAG=sel4 $R/shadow.sbatch))
ids+=($(sub --time=04:00:00 --export=ALL,TASK=turning_on_radio,INDICES="0 1 2 3 4 5 6 7 8 9",RUN_TAG=sel5 $R/shadow.sbatch))
ids+=($(sub --time=05:00:00 --export=ALL,TASK=turning_on_radio,INDICES="10 11 12 13 14 15 16 17 18 19",RUN_TAG=sel6 $R/shadow.sbatch))
ids+=($(sub --time=04:00:00 --export=ALL,TASK=picking_up_trash,INDICES="9 10 11 12 13 14",RUN_TAG=sel3 $R/shadow.sbatch))
ids+=($(sub --time=03:00:00 --export=ALL,TASK=picking_up_trash,INDICES="15 16 17 18 19",RUN_TAG=sel4 $R/shadow.sbatch))
echo "rollouts: ${ids[*]}"

# 2. Detector on tables/oracle_v2: resumes from cached chunks (166/224 done, ~127 s/chunk => ~2 h left) -> features -> score.
#    score_cpu.sbatch keeps the existing oracle scores and adds the detector scores + rewrites SCORES_V3_oracle_v2.md.
cd $E_
D=$(sub --time=06:00:00 --export=ALL,TABLE=$E_/tables/oracle_v2 detect.sbatch); D=${D%%;*}
DX=$(sub --time=04:00:00 --dependency=afterok:$D extract.sbatch tables/detector_v2/samples.parquet); DX=${DX%%;*}
S=$(sbatch --parsable --dependency=afterok:$DX score_cpu.sbatch oracle_v2)
echo "detect $D -> det-extract $DX -> score $S"

# 3. OPTIONAL (not run): rescore everything incl. the redo episodes as a new table oracle_v3 (re-extracts ~130k+ rows and
#    re-runs the detector on all frames, ~8-10 GPU-h). Uncomment once the redo rollouts are queued:
# cd $E_ && NAME=oracle_v3 bash submit_after_rollouts.sh ${ids[*]}
squeue -u $USER -o "%.10i %.9P %.18j %.3t %.9M %R" | head -40
