#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 manifest=$2
root=$V/data_all_v1
mkdir -p "$root"
[[ ! -f $root/READY ]] || exit 0
bash "$V/jobs/behavior_cpu.sh" "$root" "$V/jobs/phase2_merge.py" "$root" "$manifest"
