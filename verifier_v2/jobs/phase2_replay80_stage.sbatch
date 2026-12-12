#!/usr/bin/env bash
set -euo pipefail
V=$1 request=$2
stage=$(dirname "$request")
mkdir -p "$stage"
exec 8>"$stage/stage.lock"
flock -n 8
[[ ! -s $request ]] || exit 0
bash "$V/jobs/behavior_cpu.sh" "$stage" "$V/jobs/phase2_replay80_stage.py" "$request"
