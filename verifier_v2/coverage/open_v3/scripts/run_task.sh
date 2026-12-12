#!/bin/bash
# One task, stages A+B: candidates (labels + crops) then depth QC (two episode groups in parallel). Idempotent.
# Usage: bash scripts/run_task.sh TASK     (cwd anywhere; needs raw/, states/ and evidence/usd_open_meta_new_*.json)
set -uo pipefail
cd "$(dirname "$0")/.."
T=$1
[ -s work/cand_task$T.parquet ] || ./run_py.sh scripts/build_candidates.py work/cand_task$T.parquet $T > logs/cand_task$T.log 2>&1 || exit 1
read A B < <(./run_py.sh -c "
import pandas as pd
e=sorted(pd.read_parquet('work/cand_task$T.parquet').episode_id.unique()); h=(len(e)+1)//2
print(','.join(map(str,e[:h])), ','.join(map(str,e[h:])) or ','.join(map(str,e[:h])))" 2>/dev/null)
[ -s work/depth_task${T}_a.parquet ] || ./run_py.sh scripts/occlusion_depth.py work/cand_task$T.parquet $T work/depth_task${T}_a.parquet $A > logs/depth_task${T}_a.log 2>&1 &
[ "$A" = "$B" ] || [ -s work/depth_task${T}_b.parquet ] || ./run_py.sh scripts/occlusion_depth.py work/cand_task$T.parquet $T work/depth_task${T}_b.parquet $B > logs/depth_task${T}_b.log 2>&1 &
wait
ls work/depth_task${T}_*.parquet
