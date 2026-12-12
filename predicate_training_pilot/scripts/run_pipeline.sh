#!/bin/bash
# Reproduce the OPEN predicate pilot dataset end to end (CPU only, no simulator launch).
# Run from predicate_classifier/predicate_training_pilot. Needs HF token in ~/.cache/huggingface/token.
set -euo pipefail
SIF=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
PY="apptainer exec --env PYTHONNOUSERSITE=1 $SIF /opt/conda/envs/behavior/bin/python"
USDLIB=/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311
PYUSD="apptainer exec --env PYTHONNOUSERSITE=1 --env LD_LIBRARY_PATH=$USDLIB/bin:/opt/conda/envs/behavior/lib $SIF /opt/conda/envs/behavior/bin/python"
ASSETS=/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets
KEY=/mnt/lustre/koa/scratch/lmoroz/og/data/omnigibson.key
META_OBJ=$ASSETS/objects/top_cabinet/tynnnw/misc/metadata.json
RAW_REV=f9d2901112993d75684223820eec70722806c2c4      # behavior-1k/2026-challenge-rawdata
DEM_REV=4f50b44796641a4d526a19d9aeadc8aa51e2f2c2      # behavior-1k/2026-challenge-demos
ZIP_REV=9f0d57d465726976ed98138d3f8b8ca3e2186775      # behavior-1k/zipped-datasets
TOK=$(cat ~/.cache/huggingface/token)
D=data/demos
mkdir -p data/raw data/dataset data/asset_versions $D/meta/episodes/chunk-008 $D/data/chunk-008 \
  $D/videos/observation.rgb.zed_link_camera_0/chunk-008 $D/annotations/task-0008 evidence

# 1. Inputs: 10 episodes of task-0008 = all episodes in head-RGB video chunk-008/file-000
get() { [ -s "$2" ] || curl -sfL -H "Authorization: Bearer $TOK" -o "$2" "$1"; }
DR=https://huggingface.co/datasets/behavior-1k/2026-challenge-demos/resolve/$DEM_REV
RR=https://huggingface.co/datasets/behavior-1k/2026-challenge-rawdata/resolve/$RAW_REV
get $DR/meta/info.json $D/info.json
get $DR/meta/episodes/chunk-008/file-000.parquet $D/meta/episodes/chunk-008/file-000.parquet
get $DR/data/chunk-008/file-000.parquet $D/data/chunk-008/file-000.parquet
get $DR/videos/observation.rgb.zed_link_camera_0/chunk-008/file-000.mp4 $D/videos/observation.rgb.zed_link_camera_0/chunk-008/file-000.mp4
$PY -c "
import pandas as pd
d=pd.read_parquet('$D/meta/episodes/chunk-008/file-000.parquet')
d[d['videos/observation.rgb.zed_link_camera_0/file_index']==0][['episode_index','raw_episode_id']].to_csv('data/pilot_episodes.csv',index=False)"
for e in $(tail -n +2 data/pilot_episodes.csv | cut -d, -f2); do
  f=$(printf "episode_%08d" $e)
  get $RR/task-0008/$f.hdf5 data/raw/$f.hdf5
  get $DR/annotations/task-0008/$f.json $D/annotations/task-0008/$f.json
done
sha256sum data/raw/*.hdf5 > evidence/raw_sha256.txt   # compare with grasp_marker_inventory per_demo_inventory raw_sha256

# 2. Joint limits from the asset USD (local 3.9.0 + archived 3.7.2rc1 / 3.9.0rc5 for cross-version check)
$PYUSD scripts/read_joint_limits.py $KEY $ASSETS/objects/top_cabinet/tynnnw/usd/tynnnw.encrypted.usd > evidence/usd_joints_tynnnw.json
python3 - <<'EOF'
import json, math
d = json.load(open("evidence/usd_joints_tynnnw.json"))
js = [{"name": j["name"], "type": j["type"], "lower_deg": j["physics:lowerLimit"], "upper_deg": j["physics:upperLimit"],
       "lower_rad": math.radians(j["physics:lowerLimit"]), "upper_rad": math.radians(j["physics:upperLimit"])} for j in d["joints"]]
json.dump({"tynnnw": {"asset_version": "3.9.0", "joints": js, "openable_joint_ids": None}}, open("evidence/joint_limits.json", "w"), indent=1)
EOF
$PY scripts/fetch_asset_versions.py $ZIP_REV objects/top_cabinet/tynnnw/usd/tynnnw.encrypted.usd data/asset_versions \
  behavior-1k-assets-3.7.2rc1.zip behavior-1k-assets-3.9.0rc5.zip | tee evidence/asset_versions_md5.log
for f in data/asset_versions/*.usd; do $PYUSD scripts/read_joint_limits.py $KEY $f > evidence/usd_joints_$(basename $f .encrypted.usd).json; done

# 3. Simulator-state labels (offline OmniGibson Open rule on serialized joint state)
for f in data/raw/*.hdf5; do b=$(basename $f .hdf5); $PY scripts/extract_state_labels.py $f evidence/joint_limits.json data/dataset/labels_${b#episode_}.npz; done

# 4. Synchronization evidence
$PY scripts/check_alignment.py $D/data/chunk-008/file-000.parquet $D/meta/episodes/chunk-008/file-000.parquet data/raw evidence/alignment_proprio.jsonl
VID=$D/videos/observation.rgb.zed_link_camera_0/chunk-008/file-000.mp4
$PY scripts/check_visual_offset.py data/pilot_episodes.csv $D/meta/episodes/chunk-008/file-000.parquet $D/data/chunk-008/file-000.parquet $VID data/raw data/dataset $META_OBJ evidence/alignment_visual_cabinet.jsonl
$PY scripts/check_visual_offset_base.py data/pilot_episodes.csv $D/meta/episodes/chunk-008/file-000.parquet $VID data/raw evidence/alignment_visual_base.jsonl

# 5. Frames + joined index, QC/flags/splits, training manifest
$PY scripts/build_dataset.py data/pilot_episodes.csv $D/meta/episodes/chunk-008/file-000.parquet $D/data/chunk-008/file-000.parquet $VID $D/annotations/task-0008 data/raw data/dataset evidence/joint_limits.json $META_OBJ data/dataset
$PY scripts/label_qc.py data/dataset evidence/joint_limits.json evidence data/splits.json
$PY scripts/prepare_training_data.py data/dataset data/splits.json evidence
