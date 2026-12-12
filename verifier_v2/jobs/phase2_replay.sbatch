#!/usr/bin/env bash
# One approved task/episode per array element. Resume the pinned evaluator's partial prefix.
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 mode=$2
shift 2
manifests=("$@")
request=${manifests[${SLURM_ARRAY_TASK_ID:?}]}
[[ $request == /* && -s $request ]]
repo=$(realpath "$V/../..")
git -C "$repo" diff --quiet c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3 -- OmniGibson bddl3
root=$V/jobs/phase2_work/relational/$mode/$(basename "$request" .json)
mkdir -p "$root"
exec 8>"$root/run.lock"
flock -n 8 || exit 1
[[ ! -f $root/READY ]] || exit 0
check=$root/check
mkdir -p "$check"
bash "$V/jobs/behavior_cpu.sh" "$root" "$V/jobs/phase2_relation.py" check "$request" "$check"
if [[ $mode == check ]]; then
    touch "$root/READY"
    exit 0
fi
command -v apptainer >/dev/null || module load tools/Singularity/latest
attempt=$root/attempt-${SLURM_JOB_ID:?}_${SLURM_RESTART_COUNT:-0}
geometry=()
while IFS= read -r binding; do geometry+=(--bind "$binding"); done < "$check/binds.txt"
resume=()
shopt -s nullglob
for prior in "$root"/attempt-*/results/relations.jsonl; do
    [[ -s $prior ]] && { ln -sfn "$prior" "$root/relations.jsonl"; touch "$root/READY"; exit 0; }
done
latest=
for prior in "$root"/attempt-*/results/relations.incomplete.jsonl; do
    [[ -s $prior ]] || continue
    [[ -n $latest && ! $prior -nt $latest ]] || latest=$prior
done
[[ -z $latest ]] || resume=("$latest")
mkdir -p "$attempt"/{home,appdata,tmp}
sha256sum "$request" "$V/jobs/phase2_relation.py" "$V/data_relational/replay_relations_task.py" > "$attempt/code.sha256"
git -C "$repo" rev-parse HEAD > "$attempt/git-head.txt"
assets=/mnt/lustre/koa/scratch/lmoroz/og/data
image=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
apptainer exec --nv --cleanenv --writable-tmpfs --env OMNI_KIT_ACCEPT_EULA=YES \
    --home "$attempt/home" --bind "$repo:$repo:ro" --bind "$assets:/behavior-data:ro" \
    --bind "$root:$root:rw" "${geometry[@]}" --env OMNIGIBSON_HEADLESS=1 \
    --env OMNIGIBSON_DATA_PATH=/behavior-data --env "OMNIGIBSON_APPDATA_PATH=$attempt/appdata" \
    --env "PYTHONPATH=$repo/OmniGibson:$repo/bddl3" --env "TMPDIR=$attempt/tmp" \
    "$image" /opt/conda/envs/behavior/bin/python -Bu \
    "$V/jobs/phase2_relation.py" replay "$request" "$attempt" "${resume[@]}"
[[ -s $attempt/results/relations.jsonl ]]
ln -s "$attempt/results/relations.jsonl" "$root/relations.jsonl"
touch "$root/READY"
