#!/bin/bash
# CPU dev-sample detection (dev node). Usage: run_dev_detect.sh owlv2|gdino THREADS
set -euo pipefail
G=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding
source $G/env.sh
H=$GROUNDING_HF_HUB_CACHE
case $1 in
  owlv2) SNAP=$H/models--google--owlv2-base-patch16-ensemble/snapshots/cfd3195ba4ea9592eec887ded089f4c08eff231d ;;
  gdino) SNAP=$H/models--IDEA-Research--grounding-dino-tiny/snapshots/a2bb814dd30d776dcf7e30523b00659f4f141c71 ;;
esac
T=${2:-6}
unset APPTAINER_BIND SINGULARITY_BIND
for ds in open_hard inside_v2 toggled_v1; do
  apptainer exec --home $G/home --pwd $G --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz:ro \
    --bind $G:$G:rw "${GROUNDING_APPTAINER_ARGS[@]}" --env OMP_NUM_THREADS=$T "$GROUNDING_SIF" "$GROUNDING_PYTHON" -Bu \
    detect_frames.py --samples $G/../train_sets/$ds/samples.parquet --rows $G/dev_sample/rows_$ds.parquet \
    --out $G/dev_sample/det_$1/$ds --snapshot $SNAP --device cpu --batch 4 --workers 1 --chunk-frames 20 --threads $T
done
