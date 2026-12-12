#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 stage=$2
shift 2
tasks=("$@")
choice=${tasks[${SLURM_ARRAY_TASK_ID:?}]}
IFS=: read -r predicate task <<< "$choice"
root=$V/jobs/phase2_work/state
out=$root/$stage/$predicate/$task
mkdir -p "$out"
exec 8>"$out/run.lock"
flock -n 8 || exit 1
[[ ! -f $out/READY ]] || exit 0
cpu() { bash "$V/jobs/behavior_cpu.sh" "$root" "$@"; }
count=1
if [[ $stage == batch ]]; then
    [[ -s $root/proof/$predicate/$task/contact.png && -f $root/proof/$predicate/$task/READY ]]
    count=20
fi
cpu "$V/jobs/phase2_toggle.py" "$root" "$task" "$count" "$out" "$predicate"
if [[ $stage == proof ]]; then
    shopt -s nullglob
    tables=("$out"/*/samples.parquet)
    [[ ${#tables[@]} == 1 ]]
    cpu "$V/jobs/phase2_sheet.py" "${tables[0]}" "$out/contact.png" state
fi
touch "$out/READY"
