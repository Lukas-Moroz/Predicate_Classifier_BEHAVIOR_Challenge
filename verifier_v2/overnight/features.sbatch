#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1
encoder=$2
export SAMPLES=$V/overnight/open_v3/work/samples_v3.parquet
[[ -f $V/overnight/open_v3/work/READY ]]
export RUN_DIR=$V/overnight/$encoder/runs/${SLURM_JOB_ID:?}_${SLURM_RESTART_COUNT:-0}
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
unset EXTRACT_ARGS FEATURE_DIR
if [[ $encoder == so400m ]]; then
  exec bash "$V/overnight/so400m.sh" extract
fi
exec bash "$V/overnight/base.sh" extract
