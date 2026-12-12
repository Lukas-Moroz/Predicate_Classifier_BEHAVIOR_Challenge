#!/usr/bin/env bash
# Run on a suitable follower GPU host, for one authorized preflight only.
set -euo pipefail
[[ $# == 3 ]] || { echo "Usage: $0 VERIFIED_OVERLAY NEW_RUN_DIR SEED" >&2; exit 2; }
overlay=$(realpath "$1")
run=$2
seed=$3
port=${STAGE1_FOLLOWER_PORT:-8000}
: "${STAGE1_FOLLOWER_SIF:?Set the approved OCI-derived serving SIF}"
: "${STAGE1_FOLLOWER_SIF_SHA256:?Set the packed SIF SHA-256}"
: "${STAGE1_OCI_PROVENANCE:?Provide the image conversion log tying this SIF to the pinned OCI digest}"
image_digest=sha256:cc385ef742251649a1259621f4fe255ecb6019b460b9e7d757ee38771fdf4968
[[ "$seed" =~ ^[0-9]+$ ]]
mkdir "$run"
run=$(realpath "$run")
[[ $(sha256sum "$STAGE1_FOLLOWER_SIF" | cut -d' ' -f1) == "$STAGE1_FOLLOWER_SIF_SHA256" ]]
rg -qF "$image_digest" "$STAGE1_OCI_PROVENANCE"
rg -qF "$STAGE1_FOLLOWER_SIF_SHA256" "$STAGE1_OCI_PROVENANCE"
cp "$STAGE1_OCI_PROVENANCE" "$run/oci_conversion.log"
apptainer inspect --json "$STAGE1_FOLLOWER_SIF" > "$run/follower_image.json"
server_hash=$(sha256sum "$overlay/serve_b1k.py" | cut -d' ' -f1)
wrapper_hash=$(sha256sum "$overlay/eval_b1k_wrapper.py" | cut -d' ' -f1)
[[ "$server_hash" == 7d2b3be174763c663886f9753054911c7c6856937b0532a756a8f853c1d9d1e5 ]]
[[ "$wrapper_hash" == 7ce5c6ddc8e05481e77dee45982005453d232403884d9dd6271c5bd19713598a ]]
apptainer exec --cleanenv "$STAGE1_FOLLOWER_SIF" bash -ec '
    cd /opt/ckpt/c_gp1k_999
    find -L . -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum
' > "$run/checkpoint_files.sha256"
[[ -s "$run/checkpoint_files.sha256" ]]
checkpoint_hash=$(sha256sum "$run/checkpoint_files.sha256" | cut -d' ' -f1)
jq -n --arg digest "$image_digest" --arg ckpt "$checkpoint_hash" --arg wrapper "$wrapper_hash" \
    --arg server "$server_hash" --arg sif "$STAGE1_FOLLOWER_SIF_SHA256" --argjson seed "$seed" \
    '{serving_image_digest:$digest,checkpoint_sha256:$ckpt,wrapper_sha256:$wrapper,server_sha256:$server,
      sif_sha256:$sif,seed:$seed,follower:"c_gp1k_999"}' > "$run/server_identity.json"
(
set -x
apptainer exec --nv --cleanenv --pwd /opt/openpi-comet --bind "$run:$run" \
    --bind "$overlay/serve_b1k.py:/opt/openpi-comet/scripts/serve_b1k.py:ro" \
    --bind "$overlay/eval_b1k_wrapper.py:/opt/openpi-comet/src/openpi/shared/eval_b1k_wrapper.py:ro" \
    --env "STAGE1_TRACE_FILE=$run/server.jsonl" --env "PORT=$port" --env "SEED=$seed" \
    --env SESSIONS=1 --env BATCH_INFER=1 --env NEW_TASKS=follower --env FOLLOWER_DIR=/opt/ckpt/c_gp1k_999 \
    --env FOLLOWER_CONFIG=pi05_b1k-base --env CONTROL_MODE=receeding_horizon \
    --env MAX_LEN=32 --env TIME_WARP=2 --env WARMUP_STEPS=2 \
    "$STAGE1_FOLLOWER_SIF" /opt/entrypoint.sh
) 2>&1 | tee "$run/follower.log"
