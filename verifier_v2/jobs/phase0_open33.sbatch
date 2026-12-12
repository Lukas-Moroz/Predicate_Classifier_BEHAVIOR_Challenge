#!/usr/bin/env bash
# Restore only the missing task, then run unchanged assembly on all 26 development tasks.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1
old=$V/overnight/open_v3
root=$V/jobs/open33_work
mkdir -p "$root"/{evidence,scripts,states,work,proof,archive}
exec 8>"$root/run.lock"
flock -n 8 || exit 1
cd "$root"
[[ ! -f work/READY ]] || exit 0
for f in "$old"/scripts/*.py "$old"/evidence/usd_*.json; do
    if [[ $f == */scripts/* ]]; then dir=scripts; else dir=evidence; fi
    [[ -e $dir/${f##*/} ]] || cp -p "$f" "$dir/"
done
[[ -e raw ]] || ln -s "$old/raw" raw
for f in "$old"/states/0033*.npz; do [[ -e states/${f##*/} ]] || ln -s "$f" states/; done
for f in "$old"/work/{cand_task*.parquet,depth_task*_all.parquet,tasks.json}; do
    [[ -e work/${f##*/} ]] || ln -s "$f" work/
done
run() { bash "$V/jobs/behavior_cpu.sh" "$root" "$@"; }
run_usd() { run "$V/data_open_v2/scripts/read_usd_open_meta.py" \
    /mnt/lustre/koa/scratch/lmoroz/og/data/omnigibson.key "$@"; }
member=objects/bottom_cabinet_no_top/gjrero/usd/gjrero.encrypted.usd
old_usd=$root/archive/gjrero-recording.encrypted.usd
new_usd=/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets/$member
reference=9ccd8f7929dd6f8c99bcd03ef0659ddc
if [[ ! -s $old_usd ]]; then
    cp -p "${2:?missing recording-matched asset}" "$old_usd.tmp"
    mv "$old_usd.tmp" "$old_usd"
fi
printf '%s  %s\n' "$reference" "$old_usd" | md5sum -c -
if [[ ! -f evidence/GJRERO_READY ]]; then
    run_usd "$root/proof/archive.json" "gjrero=$old_usd"
    run_usd "$root/proof/installed.json" "gjrero=$new_usd"
    run "$V/jobs/phase0_open33_verify.py" "$root" "$reference"
    touch evidence/GJRERO_READY
fi
if [[ ! -f proof/READY ]]; then
    OPEN_V3_EPISODES=1 run scripts/build_candidates.py proof/candidates.parquet 33
    run "$V/jobs/phase2_sheet.py" proof/candidates.parquet proof/contact.png open
    touch proof/READY
fi
if [[ ! -s work/cand_task33.parquet ]]; then
    OPEN_V3_EPISODES=20 run scripts/build_candidates.py work/cand_task33.parquet.tmp 33
    mv work/cand_task33.parquet.tmp work/cand_task33.parquet
fi
if [[ ! -s work/depth_task33_all.parquet ]]; then
    episodes=$(run -c 'import pandas as p; print(",".join(map(str, sorted(p.read_parquet("work/cand_task33.parquet", columns=["episode_id"]).episode_id.unique()))))')
    [[ -n $episodes ]]
    run scripts/occlusion_depth.py work/cand_task33.parquet 33 work/depth_task33_all.parquet.tmp "$episodes"
    mv work/depth_task33_all.parquet.tmp work/depth_task33_all.parquet
fi
run scripts/assemble_v3.py
run "$V/jobs/phase2_validate_pool.py" work/samples_v3.parquet open_repair
sha256sum work/samples_v3.parquet work/samples_extra.parquet > work/dataset.sha256
touch work/READY
