#!/bin/bash
# Truth-label rule build (DATA_REPORT.md 'Relational label rule, v2'). Regress task 67, then all tasks.
cd "$(dirname "$0")"
sif=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
python_in_sif=/opt/conda/envs/behavior/bin/python
usdlib=/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311
pyusd=(apptainer exec --env PYTHONNOUSERSITE=1 --env OPENBLAS_NUM_THREADS=1 --env LD_LIBRARY_PATH="$usdlib/bin:/opt/conda/envs/behavior/lib" "$sif" "$python_in_sif" -B)
"${pyusd[@]}" build_relational_v2.py ontop_v2 --tasks 67 70 85 > ontop_v2_build.log 2>&1
