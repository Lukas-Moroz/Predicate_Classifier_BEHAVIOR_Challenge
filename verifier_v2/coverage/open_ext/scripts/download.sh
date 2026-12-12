#!/bin/bash
# Download the minimal public BEHAVIOR-1K 2026 challenge files for the verifier_v2 OPEN dataset.
# Pinned revisions (same as predicate_training_pilot). Idempotent: existing non-empty files are skipped.
# Usage: bash scripts/download.sh   (run from verifier_v2/data). Needs HF token in ~/.cache/huggingface/token.
set -euo pipefail
RAW_REV=f9d2901112993d75684223820eec70722806c2c4      # behavior-1k/2026-challenge-rawdata
DEM_REV=4f50b44796641a4d526a19d9aeadc8aa51e2f2c2      # behavior-1k/2026-challenge-demos
TOK=$(cat ~/.cache/huggingface/token)
DR=https://huggingface.co/datasets/behavior-1k/2026-challenge-demos/resolve/$DEM_REV
RR=https://huggingface.co/datasets/behavior-1k/2026-challenge-rawdata/resolve/$RAW_REV
D=raw/demos
get() { mkdir -p "$(dirname "$2")"; [ -s "$2" ] || { echo "GET $1"; curl -sfL --retry 3 -H "Authorization: Bearer $TOK" -o "$2.part" "$1" && mv "$2.part" "$2"; }; }

# task chunk  video file indices  raw episode ids (first 8 episodes of the task in published order)
declare -A VIDS=( [011]="000 001" [025]="000 001" [067]="000" [070]="000" [002]="000 001" )
declare -A EPS=(
  [011]="110010 110020 110030 110040 110050 110060 110070 110080"
  [025]="250020 250030 250040 250050 250080 250090 250100 250110"
  [067]="670010 670020 670030 670040 670050 670070 670080 670100"
  [070]="700050 700060 700070 700110 700120 700140 700150 700160"
  [002]="20010 20020 20030 20040 20050 20060 20070 20080"
)
TASKS=${TASKS:-"011 025 067 070 002"}
get $DR/meta/info.json $D/meta/info.json
for t in $TASKS; do
  get $DR/meta/episodes/chunk-$t/file-000.parquet $D/meta/episodes/chunk-$t/file-000.parquet
  get $DR/data/chunk-$t/file-000.parquet $D/data/chunk-$t/file-000.parquet
  for v in ${VIDS[$t]}; do
    get $DR/videos/observation.rgb.zed_link_camera_0/chunk-$t/file-$v.mp4 $D/videos/observation.rgb.zed_link_camera_0/chunk-$t/file-$v.mp4
  done
  for e in ${EPS[$t]}; do
    f=$(printf "episode_%08d" $e)
    get $DR/annotations/task-0$t/$f.json $D/annotations/task-0$t/$f.json
    get $RR/task-0$t/$f.hdf5 raw/rawdata/task-0$t/$f.hdf5
  done
done
echo DONE
