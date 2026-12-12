#!/bin/bash
# Offset validation, 2 episodes per new task (first episodes of video file-000).
set -euo pipefail
cd "$(dirname "$0")/.."
SIF=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
PY="apptainer exec --env PYTHONNOUSERSITE=1 $SIF /opt/conda/envs/behavior/bin/python"
$PY scripts/check_offset.py 67 2 evidence/offset_check_task0067.jsonl fridge_dszchb_0 bottom_cabinet_no_top_rkgjer_0
$PY scripts/check_offset.py 11 2 evidence/offset_check_task0011.jsonl top_cabinet_lkxmne_1
$PY scripts/check_offset.py 25 2 evidence/offset_check_task0025.jsonl fridge_petcxr_0
$PY scripts/check_offset.py 70 2 evidence/offset_check_task0070.jsonl fridge_petcxr_0 microwave_hjjxmi_0
$PY scripts/check_offset.py 2 2 evidence/offset_check_task0002.jsonl bottom_cabinet_rhdbzv_0
