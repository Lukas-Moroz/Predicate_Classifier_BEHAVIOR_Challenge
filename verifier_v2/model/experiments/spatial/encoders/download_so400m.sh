#!/bin/bash
# Download google/siglip-so400m-patch14-384 at a pinned revision into experiments/spatial/hf_cache/hub.
# Same SIF + overlay as verifier_v2/encoder/env.sh, but ONLINE (no HF_HUB_OFFLINE) and the cache bound rw.
# Revision pinned on 2026-11-30 from https://huggingface.co/api/models/google/siglip-so400m-patch14-384/revision/main
set -euo pipefail
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
source /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/encoder/env.sh
MODEL_ID=google/siglip-so400m-patch14-384
REVISION=9fdffc58afc957d1a03a25b10dba0329ab15c2a3
mkdir -p "$S/hf_cache/hub" "$S/encoders/home"
apptainer exec --cleanenv --home "$S/encoders/home" \
    --bind "$ENCODER_DEPS_SRC:/siglip-deps:ro" --bind "$ENCODER_OVERLAY:$ENCODER_OVERLAY:ro" \
    --bind "$S:$S:rw" --env PYTHONNOUSERSITE=1 --env "PYTHONPATH=$ENCODER_OVERLAY" --env HF_HUB_DISABLE_TELEMETRY=1 \
    --env "HF_HUB_CACHE=$S/hf_cache/hub" \
    "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$S/encoders/download.py" "$MODEL_ID" "$REVISION" "$S/hf_cache/hub"
echo "# exit $?"
