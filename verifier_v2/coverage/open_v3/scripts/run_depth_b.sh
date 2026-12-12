#!/bin/bash
# Stage B second pass: episodes whose depth file was not yet downloaded in the first pass (run_depth.sh).
set -uo pipefail
cd "$(dirname "$0")/.."
SIF=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
PY="apptainer exec --env PYTHONNOUSERSITE=1 $SIF /opt/conda/envs/behavior/bin/python"
$PY scripts/occlusion_depth.py work/candidates.parquet 11 work/depth_task11_b.parquet 2206,2207 > logs/depth_task11_b.log 2>&1 &
$PY scripts/occlusion_depth.py work/candidates.parquet 2 work/depth_task2_b.parquet 405,406,407 > logs/depth_task2_b.log 2>&1 &
$PY scripts/occlusion_depth.py work/candidates.parquet 25 work/depth_task25_b.parquet 5004,5005,5006,5007 > logs/depth_task25_b.log 2>&1 &
$PY scripts/occlusion_depth.py work/candidates.parquet 67 work/depth_task67_b.parquet 13407 > logs/depth_task67_b.log 2>&1 &
$PY scripts/occlusion_depth.py work/candidates.parquet 70 work/depth_task70_b.parquet 14005,14006,14007 > logs/depth_task70_b.log 2>&1 &
wait
