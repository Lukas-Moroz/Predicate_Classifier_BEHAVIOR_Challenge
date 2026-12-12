#!/usr/bin/env bash
#SBATCH --account=uh
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --cpus-per-task=18
#SBATCH --mem=100G
#SBATCH --time=1-00:00:00
# CPU variant of jobs/dataset_features.sbatch (identical except DEVICE=cpu, for a GPU queue that estimated a 1-week
# wait). Same encoder, same pipeline (overnight/<enc>.sh extract: smoke -> chunked, resumable extraction).
# Usage: sbatch features_cpu.sbatch <V> <base|so400m> <samples.parquet> <out> <kind>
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
export DEVICE=cpu SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-20} WORKERS=4
unset EXTRACT_ARGS FEATURE_DIR
pipeline="$RUN_DIR.pipeline.sh"
sed -e "s|^FEATURE_ROOT=.*|FEATURE_ROOT=\$NEW_FEATURE_ROOT|" \
    -e "s/apptainer exec /apptainer exec --writable-tmpfs /" "$V/overnight/$encoder.sh" > "$pipeline"
exec bash "$pipeline" extract
