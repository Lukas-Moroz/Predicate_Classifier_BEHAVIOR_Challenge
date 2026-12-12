#!/usr/bin/env bash
# One restore or parity preflight. This launcher has no calibration or paired execution mode.
set -euo pipefail
[[ $# -ge 3 ]] || { echo "Usage: $0 restore|parity SPEC_JSON NEW_RUN_DIR [runner args]" >&2; exit 2; }
mode=$1
spec=$(realpath "$2")
run=$3
shift 3
[[ "$mode" == restore || "$mode" == parity ]]
here=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
: "${STAGE1_SIM_SIF:?Set a writer-compatible simulator SIF}"
: "${STAGE1_SIM_SHA256:?Set the approved simulator SIF SHA-256}"
: "${STAGE1_ASSETS:?Set OmniGibson asset directory}"
site_python=/opt/conda/envs/behavior/bin/python
mkdir "$run"
run=$(realpath "$run")
[[ $(sha256sum "$STAGE1_SIM_SIF" | cut -d' ' -f1) == "$STAGE1_SIM_SHA256" ]]
git -C "$repo" show f93a3459e:challenge_experiments/quest_teleop/rewind.py > "$run/rewind.py"
git -C "$repo" rev-parse f93a3459e > "$run/sim_source_commit.txt"
cp "$spec" "$run/spec.json"
apptainer inspect --json "$STAGE1_SIM_SIF" > "$run/sim_image.json"
printf '%s\n' "$STAGE1_SIM_SHA256" > "$run/sim_image.sha256"
binds=(--bind "$repo:$repo:ro" --bind "$run:$run" --bind "$STAGE1_ASSETS:/data:ro")
snapshot=$(jq -er '.snapshot' "$spec")
robot=$(jq -er '.robot_config' "$spec")
for path in "$snapshot" "$robot"; do
    [[ "$path" = /* && -r "$path" ]]
    d=$(dirname "$path")
    binds+=(--bind "$d:$d:ro")
done
if [[ -n "${STAGE1_OG_SOURCE:-}" ]]; then
    binds+=(--bind "$STAGE1_OG_SOURCE:/behavior-src/OmniGibson/omnigibson:ro")
fi
(
set -x
apptainer exec --nv --cleanenv "${binds[@]}" --env OMNIGIBSON_HEADLESS=1 \
    --env OMNIGIBSON_DATA_PATH=/data --env PYTHONNOUSERSITE=1 \
    "$STAGE1_SIM_SIF" "$site_python" -Bu "$here/run_preflight.py" "$mode" --repo "$repo" \
    --spec "$run/spec.json" --rewind-file "$run/rewind.py" --output "$run/results" "$@"
) 2>&1 | tee "$run/execution.log"
