#!/bin/bash
# Stage B for the rows added by the relaxed visibility rule (candidates v2); v1 rows are carried by carry_depth.py.
set -uo pipefail
cd "$(dirname "$0")/.."
SIF=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
PY="apptainer exec --env PYTHONNOUSERSITE=1 $SIF /opt/conda/envs/behavior/bin/python"
run() { $PY scripts/occlusion_depth.py work/candidates_v2_new.parquet $1 work/depth_task$1_new_$2.parquet $3 > logs/depth_new_task$1_$2.log 2>&1; }
run 8 a 1600,1601,1602,1603,1604 & run 8 b 1605,1606,1607,1608,1609 &
run 2 a 400,401,402,403 & run 2 b 404,405,406,407 &
run 11 a 2200,2201,2202,2203 & run 11 b 2204,2205,2206,2207 &
run 25 a 5000,5001,5002,5003 & run 25 b 5004,5005,5006,5007 &
run 67 a 13400,13401,13402,13403 & run 67 b 13404,13405,13406,13407 &
run 70 a 14000,14001,14002,14003 & run 70 b 14004,14005,14006,14007 &
wait
