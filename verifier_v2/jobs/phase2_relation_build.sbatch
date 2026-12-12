#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 stage=$2
shift 2
manifests=("$@")
request=${manifests[${SLURM_ARRAY_TASK_ID:?}]}
root=$V/jobs/phase2_work/relational/$stage/$(basename "$request" .json)
[[ -s $root/relations.jsonl && -f $root/READY ]]
out=$root/build
mkdir -p "$out"
[[ ! -f $out/READY ]] || exit 0
bash "$V/jobs/behavior_cpu.sh" "$root" "$V/jobs/phase2_relation_build.py" "$request" "$root/relations.jsonl" "$out"
if [[ $stage == proof ]]; then
    bash "$V/jobs/behavior_cpu.sh" "$root" "$V/jobs/phase2_sheet.py" "$out/samples.parquet" "$out/contact.png" relation
fi
touch "$out/READY"
