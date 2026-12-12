#!/bin/bash
# Rebuild verifier_v2/data end to end (CPU only, no simulator, no GPU). Run from anywhere.
# Needs: HF token in ~/.cache/huggingface/token, the BEHAVIOR container, local assets + omnigibson.key,
# and the pilot's task-0008 inputs in ../../predicate_training_pilot/data (read-only).
set -euo pipefail
cd "$(dirname "$0")/.."
SIF=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
PY="apptainer exec --env PYTHONNOUSERSITE=1 $SIF /opt/conda/envs/behavior/bin/python"
USDLIB=/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311
PYUSD="apptainer exec --env PYTHONNOUSERSITE=1 --env LD_LIBRARY_PATH=$USDLIB/bin:/opt/conda/envs/behavior/lib $SIF /opt/conda/envs/behavior/bin/python"
A=/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets/objects
KEY=/mnt/lustre/koa/scratch/lmoroz/og/data/omnigibson.key
mkdir -p logs evidence work states

# 1. Downloads (pinned revisions; idempotent)
TASKS="067 011 025 070 002" bash scripts/download.sh > logs/download.log 2>&1
bash scripts/download_depth.sh > logs/download_depth.log 2>&1
M=""; for m in fridge/dszchb fridge/petcxr bottom_cabinet_no_top/rkgjer bottom_cabinet_no_top/gjeoer top_cabinet/lkxmne \
  microwave/abzvij microwave/hjjxmi bottom_cabinet/rhdbzv; do M="$M,objects/$m/usd/${m#*/}.encrypted.usd"; done
mkdir -p raw/asset_versions
$PY scripts/fetch_asset_versions.py 9f0d57d465726976ed98138d3f8b8ca3e2186775 ${M#,} raw/asset_versions \
  behavior-1k-assets-3.7.2rc1.zip > logs/fetch_asset_versions.log 2>&1

# 2. Joint limits + Open metadata from USD (local 3.9.0 and archived 3.7.2rc1)
args=""; for m in fridge/dszchb fridge/petcxr bottom_cabinet_no_top/rkgjer bottom_cabinet_no_top/gjeoer top_cabinet/lkxmne \
  top_cabinet/tynnnw microwave/abzvij microwave/hjjxmi bottom_cabinet/rhdbzv bottom_cabinet/fancyy dishwasher/ynrhuk oven/ffitak; do
  args="$args ${m#*/}=$A/$m/usd/${m#*/}.encrypted.usd"; done
$PYUSD scripts/read_usd_open_meta.py $KEY evidence/usd_open_meta_local3.9.0.json $args > logs/usd_local.log 2>&1
args=""; for f in raw/asset_versions/*.usd; do b=$(basename $f .encrypted.usd); args="$args ${b#*__}=$f"; done
$PYUSD scripts/read_usd_open_meta.py $KEY evidence/usd_open_meta_3.7.2rc1.json $args > logs/usd_3.7.2rc1.log 2>&1

# 3. Raw state extraction (objects + robot base), offset checks, transition QC
bash scripts/run_extract.sh > logs/extract_states.log 2>&1
bash scripts/run_offset_checks.sh > logs/offset_checks.log 2>&1
$PY scripts/qc_transitions.py evidence/qc_transitions.csv > logs/qc_transitions.log 2>&1

# 4. Candidates (labels + projected crops), depth QC, assembly, contact sheets, manifest
$PY scripts/build_candidates.py work/candidates.parquet > logs/build_candidates.log 2>&1
bash scripts/run_depth.sh   # all rows. (The delivered build computed v1-rule rows with this script and the rows added by
                            # the relaxed close-up rule with carry_depth.py + run_depth_new.sh; per-row computation is identical.)
$PY scripts/assemble.py > logs/assemble.log 2>&1
$PY scripts/contact_sheets.py evidence/contact_sheets > logs/contact_sheets.log 2>&1
$PY scripts/make_manifest.py > logs/manifest.log 2>&1
