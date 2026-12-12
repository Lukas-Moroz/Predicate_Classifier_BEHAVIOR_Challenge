#!/usr/bin/env bash
# Run on an authenticated GCS host. Creates a new stage and preserves object generations.
set -euo pipefail
[[ $# == 3 ]] || { echo "Usage: $0 discover|fetch STAGE SELECTED_URIS_OR_DASH" >&2; exit 2; }
mode=$1
stage=$2
selected=$3
task=boxing_food_after_dinner
bucket=gs://behavior-26
command -v gcloud >/dev/null
gcloud auth print-access-token >/dev/null
if [[ "$mode" == discover ]]; then
    mkdir "$stage"
    gcloud storage cp "$bucket/fleet/manifest/$task.jsonl" "$bucket/fleet/manifest/$task.groups.json" "$stage/"
    gcloud storage ls "$bucket/fleet/snapshots/$task/**/phases.json" > "$stage/demo_phase_uris.txt"
    for batch in new50_pilot2_20261007 new50_25ep_20261008 new50_main_20261008; do
        gcloud storage ls "$bucket/harvest/$batch/$task/**/case.json" > "$stage/$batch.txt"
    done
elif [[ "$mode" == fetch ]]; then
    [[ -s "$selected" ]]
    mkdir "$stage"
    mkdir "$stage/payload"
    printf 'uri\tgeneration\trelative_path\tsha256\n' > "$stage/transfer.tsv"
    while IFS= read -r uri || [[ -n "$uri" ]]; do
        [[ -z "$uri" || "$uri" == \#* ]] && continue
        [[ "$uri" == "$bucket/"* ]]
        [[ "$uri" == *"/$task/"* || "$uri" == "$bucket/fleet/manifest/$task."* ||
           "$uri" == "$bucket/fleet/rollouts/"*"/out/${task}__"* ]]
        [[ "$uri" != *[[:space:]]* && "$uri" != *'#'* && "$uri" != *'/../'* ]]
        key=${uri#"$bucket/"}
        target="$stage/payload/$key"
        [[ ! -e "$target" ]]
        generation=$(gcloud storage objects describe "$uri" --format='value(generation)')
        [[ "$generation" =~ ^[0-9]+$ ]]
        mkdir -p "$(dirname "$target")"
        gcloud storage cp "$uri#$generation" "$target"
        read -r hash _ < <(sha256sum "$target")
        printf '%s\t%s\t%s\t%s\n' "$uri" "$generation" "payload/$key" "$hash" >> "$stage/transfer.tsv"
    done < "$selected"
    [[ $(wc -l < "$stage/transfer.tsv") -gt 1 ]]
    (cd "$stage" && { printf '%s\0' transfer.tsv; find payload -type f -print0; } | sort -z | xargs -0 sha256sum > SHA256SUMS)
else
    exit 2
fi
