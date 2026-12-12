#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1
root=$V/jobs/phase2_work
mkdir -p "$root"
bash "$V/jobs/behavior_cpu.sh" "$root" "$V/jobs/phase2_replay_audit.py" "$root/replay_plan.json"
