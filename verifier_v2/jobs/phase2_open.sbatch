#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 stage=$2
shift 2
entries=("$@")
entry=${entries[${SLURM_ARRAY_TASK_ID:?}]}
IFS=: read -r category task <<< "$entry"
[[ $category =~ ^[a-z_]+$ && $task =~ ^[0-9]+$ ]]
root=$V/jobs/open-$stage-$task-$category
mkdir -p "$root"/{scripts,raw,states,evidence,work,archive}
exec 8>"$root/run.lock"
flock -n 8 || exit 1
[[ ! -f $root/READY ]] || exit 0
for file in "$V"/overnight/open_v3/scripts/*.py; do
    [[ -e $root/scripts/${file##*/} ]] || cp -p "$file" "$root/scripts/"
done
count=1
if [[ $stage == batch ]]; then
    [[ -s $V/jobs/phase2_work/open_approvals/$category.txt ]]
    count=20
fi
cpu() { bash "$V/jobs/behavior_cpu.sh" "$root" "$@"; }
cd "$root"
export OPEN_V3_EPISODES=$count
cpu "$V/jobs/phase2_open.py" metadata "$root" "$category" "$task"
cpu scripts/fetch_task.py "$task"
cpu "$V/jobs/phase2_open.py" build "$root" "$category" "$task"
if [[ $stage == proof ]]; then
    cpu "$V/jobs/phase2_sheet.py" work/cand_task"$task".parquet contact.png open
elif [[ ! -f work/READY ]]; then
    cpu "$V/jobs/phase2_open.py" assemble "$root" "$category" "$task"
    touch work/READY
fi
touch READY
