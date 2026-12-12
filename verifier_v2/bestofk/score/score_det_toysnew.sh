#!/bin/bash
# Detector variant for toys scenes 311-320 (det_frames_toysnew_20261208): score primary (tau 0.01) + sweep (0.1/0.2/0.3),
# option-rescore, merge with the existing det_all_* (214 episodes, no overlap: 311-320 were not in batch1/batch2), arms.
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score; V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
module load tools/Singularity/latest >/dev/null 2>&1; source $V/encoder/env.sh; cd /tmp
P() { apptainer exec --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz "${ENCODER_APPTAINER_ARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -B "$@"; }
feat() { local F; F=$(grep -l "$1/samples.parquet" $S/features/$2/*/*.json 2>/dev/null | head -1); [ -n "$F" ] && dirname "$F"; }
for e in so400m base; do
  for pair in "detsel_toysnew_20261208:" "detsel_toysnew_20261208_tau0.1:_tau0.1" "detsel_toysnew_20261208_tau0.2:_tau0.2" "detsel_toysnew_20261208_tau0.3:_tau0.3"; do
    T=$S/tables/${pair%%:*}; t=${pair##*:}; O=$S/scored/det_toysnew${t}_$e
    F=$(feat $T $e); [ -n "$F" ] || { echo "NO FEATURES for $T $e"; continue; }
    echo "== det_toysnew${t} $e ($F)"
    [ -e $O ] || P $S/score_bok_det.py score --table $T --features $F --classifier $V/bestofk/classifier_plus_$e --out $O | head -4
    [ -e ${O}_opt ] || P $S/rescore_options.py --scored $O --out ${O}_opt --check | grep -v '^check'
    M=$S/scored/det_all20${t}_${e}_opt
    [ -e $M ] || P $S/merge_det.py --scored $S/scored/det_all${t}_${e}_opt ${O}_opt --out $M
    P $S/bok_analysis.py --scored $M --out $S/results/DET20_${e}${t}.md > /dev/null
  done
done
echo done
