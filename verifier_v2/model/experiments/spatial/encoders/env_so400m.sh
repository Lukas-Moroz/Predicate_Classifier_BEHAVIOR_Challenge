# experiments/spatial/encoders/env_so400m.sh -- source me AFTER verifier_v2/encoder/env.sh (bash).
# Same SIF + overlay (transformers 4.53.2 etc.) as encoder/env.sh; only the HF cache and snapshot point at
# experiments/spatial/hf_cache (google/siglip-so400m-patch14-384, pinned revision). Nothing is written by sourcing.
SPATIAL_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
SO400M_MODEL_ID=google/siglip-so400m-patch14-384
SO400M_REVISION=9fdffc58afc957d1a03a25b10dba0329ab15c2a3
SO400M_HF_CACHE=$SPATIAL_DIR/hf_cache
SO400M_SNAPSHOT=$SO400M_HF_CACHE/hub/models--google--siglip-so400m-patch14-384/snapshots/$SO400M_REVISION
SO400M_APPTAINER_ARGS=(--cleanenv
    --bind "$ENCODER_DEPS_SRC:/siglip-deps:ro"
    --bind "$ENCODER_OVERLAY:$ENCODER_OVERLAY:ro"
    --bind "$SO400M_HF_CACHE:$SO400M_HF_CACHE:ro"
    --env PYTHONNOUSERSITE=1
    --env "PYTHONPATH=$ENCODER_OVERLAY"
    --env HF_HUB_OFFLINE=1 --env TRANSFORMERS_OFFLINE=1 --env HF_HUB_DISABLE_TELEMETRY=1
    --env "HF_HUB_CACHE=$SO400M_HF_CACHE/hub")
