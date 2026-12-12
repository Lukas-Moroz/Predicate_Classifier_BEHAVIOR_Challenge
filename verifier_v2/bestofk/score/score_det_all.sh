#!/bin/bash
# Score the detector variant for batch1 (primary tau + sweep), option-rescore, then best-of-K arms with batch1+batch2.
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score; V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
module load tools/Singularity/latest >/dev/null 2>&1; source $V/encoder/env.sh; cd /tmp
P() { apptainer exec --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz "${ENCODER_APPTAINER_ARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -B "$@"; }
feat() { local F; F=$(grep -l "$1/samples.parquet" $S/features/$2/*/*.json 2>/dev/null | head -1); [ -n "$F" ] && dirname "$F"; }
for e in so400m base; do
  for pair in "detsel_b1_20261207:det_b1" "detsel_20261207_tau0.1:det_b1_tau0.1" "detsel_20261207_tau0.2:det_b1_tau0.2" "detsel_20261207_tau0.3:det_b1_tau0.3"; do
    T=$S/tables/${pair%%:*}; O=$S/scored/${pair##*:}_$e
    F=$(feat $T $e); [ -n "$F" ] || { echo "NO FEATURES for $T $e"; continue; }
    echo "== ${pair##*:} $e ($F)"
    [ -e $O ] || P $S/score_bok_det.py score --table $T --features $F --classifier $V/bestofk/classifier_plus_$e --out $O | head -4
    [ -e ${O}_opt ] || P $S/rescore_options.py --scored $O --out ${O}_opt --check | grep -v '^check'
  done
  for t in 0.1 0.2 0.3; do
    M=$S/scored/det_all_tau${t}_${e}_opt
    [ -e $M ] || P $S/merge_det.py --scored $S/scored/det_b1_tau${t}_${e}_opt $S/scored/det_b2_tau${t}_${e}_opt --out $M
    P $S/bok_analysis.py --scored $M --out $S/results/DET_${e}_tau$t.md > /dev/null
  done
done
echo done
