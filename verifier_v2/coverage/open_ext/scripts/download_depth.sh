#!/bin/bash
# Head depth videos (for the occlusion check only; never a model input). Same pinned revision.
set -euo pipefail
cd "$(dirname "$0")/.."
DEM_REV=4f50b44796641a4d526a19d9aeadc8aa51e2f2c2
TOK=$(cat ~/.cache/huggingface/token)
DR=https://huggingface.co/datasets/behavior-1k/2026-challenge-demos/resolve/$DEM_REV
K=videos/observation.depth_linear.zed_link_camera_0
get() { mkdir -p "$(dirname "$2")"; [ -s "$2" ] || { echo "GET $1"; curl -sfL --retry 3 -H "Authorization: Bearer $TOK" -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
# file indices from meta (depth files hold fewer episodes than RGB files)
for tv in 067:000 067:001 011:000 011:001 011:002 025:000 025:001 025:002 025:003 070:000 070:001 002:000 002:001 002:002 002:003; do
  t=${tv%:*}; v=${tv#*:}
  get $DR/$K/chunk-$t/file-$v.mp4 raw/demos/$K/chunk-$t/file-$v.mp4
done
echo DONE
