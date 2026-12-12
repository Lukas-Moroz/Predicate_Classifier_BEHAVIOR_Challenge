#!/bin/bash
# Oracle-crop scoring of a new rollout table (score_bok.py + controls.py + option rescoring), both encoders.
# usage: TABLE=<tables/x> TAG=<name> bash score_oracle_batch.sh
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score; V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
: "${TABLE:?}" "${TAG:?}"
module load tools/Singularity/latest >/dev/null 2>&1; source $V/encoder/env.sh; cd /tmp
P() { apptainer exec --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz "${ENCODER_APPTAINER_ARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -B "$@"; }
T=$S/$TABLE
for e in so400m base; do
  F=$(grep -l "$T/samples.parquet" $S/features/$e/*/*.json 2>/dev/null | head -1); F=$(dirname "$F")
  O=$S/scored/${TAG}_$e
  [ -e $O ] || P $S/score_bok.py --table $T --features $F --classifier $V/bestofk/classifier_plus_$e --out $O
  [ -e ${O}_opt ] || P $S/rescore_options.py --scored $O --out ${O}_opt | tail -4
done
[ -e $S/scored/${TAG}_controls ] || P $S/controls.py --scored $S/scored/${TAG}_so400m --table $T --out $S/scored/${TAG}_controls
echo done
