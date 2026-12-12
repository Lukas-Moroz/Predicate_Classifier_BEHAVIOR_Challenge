#!/bin/bash
# Extract per-row object/robot state from every raw HDF5 (new tasks + pilot task 0008, read-only).
set -euo pipefail
cd "$(dirname "$0")/.."
SIF=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
PY="apptainer exec --env PYTHONNOUSERSITE=1 $SIF /opt/conda/envs/behavior/bin/python"
mkdir -p states
for f in raw/rawdata/task-*/*.hdf5 ../../predicate_training_pilot/data/raw/episode_*.hdf5; do
  b=$(basename $f .hdf5); [ -s states/${b#episode_}.npz ] || $PY scripts/extract_states.py $f states/${b#episode_}.npz
done
