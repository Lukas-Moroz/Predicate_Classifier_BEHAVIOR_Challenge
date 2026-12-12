#!/usr/bin/env bash
# Fetch only the verified ~5.4 MB shipped source layer, without model weights.
set -euo pipefail
[[ $# == 1 && ! -e "$1" ]]
dest=$1
layer=bb1d46ecfc64ebac56692040e5c65e8ebbb7066ca1a6a41efb0333560d039092
token=$(curl -fsS --max-time 15 'https://ghcr.io/token?service=ghcr.io&scope=repository:haw-ai-i/b1k-submission:pull' | jq -er .token)
staging=$(mktemp)
trap 'rm -f "$staging"' EXIT
curl -fsSL --max-time 45 --max-filesize 6000000 --header "Authorization: Bearer $token" \
    "https://ghcr.io/v2/haw-ai-i/b1k-submission/blobs/sha256:$layer" -o "$staging"
printf '%s  %s\n' "$layer" "$staging" | sha256sum -c -
( set -o noclobber; cat "$staging" > "$dest" )
