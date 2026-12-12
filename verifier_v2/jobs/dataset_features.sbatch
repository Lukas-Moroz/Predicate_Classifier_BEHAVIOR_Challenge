#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 encoder=$2
export SAMPLES=$3
out=$4 kind=$5
[[ $encoder == base || $encoder == so400m ]]
mkdir -p "$out/features" "$out/runs"
bash "$V/jobs/behavior_cpu.sh" "$out" "$V/jobs/phase2_validate_pool.py" "$SAMPLES" "$kind"
export NEW_FEATURE_ROOT=$out/features
export RUN_DIR=$out/runs/${SLURM_JOB_ID:?}_${SLURM_RESTART_COUNT:-0}
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
unset EXTRACT_ARGS FEATURE_DIR
pipeline="$RUN_DIR.pipeline.sh"
sed -e 's|^FEATURE_ROOT=.*|FEATURE_ROOT=$NEW_FEATURE_ROOT|' \
    -e 's/apptainer exec /apptainer exec --writable-tmpfs /' "$V/overnight/$encoder.sh" > "$pipeline"
exec bash "$pipeline" extract
