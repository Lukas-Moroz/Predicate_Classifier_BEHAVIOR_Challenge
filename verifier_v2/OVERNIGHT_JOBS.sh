#!/usr/bin/env bash
set -euo pipefail
scontrol update JobId=15711152 ExcNodeList= || echo 'Queue update failed; check job 15711152' >&2
unset APPTAINER_BIND SINGULARITY_BIND
V=$(cd "$(dirname "$0")" && pwd)
KOA=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
[[ ! $V -ef $KOA ]] || V=$KOA
D=$V/overnight
mkdir -p "$D/logs"
exec 9>"$D/submissions.lock"
flock -n 9 || { echo 'Another launcher is active' >&2; exit 1; }
submit() {
  local label=$1 kind=$2 id
  shift 2
  local -a common=(--parsable --requeue --open-mode=append "--job-name=$label" "--output=$D/logs/%x-%j.log")
  if [[ $kind == gpu ]]; then
    id=$(sbatch "${common[@]}" --partition=gpu,kill-shared --gres=gpu:NV-RTX5000:1 --account=uh "$@" ||
         sbatch "${common[@]}" --partition=gpu,kill-shared --gres=gpu:NV-RTX5000:1 "$@") || return
  else
    id=$(sbatch "${common[@]}" --partition=shared,kill-shared "$@") || return
  fi
  id=${id%%;*}
  [[ $id =~ ^[0-9]+$ ]] || return 1
  printf '%s %s\n' "$label" "$id" | tee -a "$D/submissions.log" >&2
  printf '%s\n' "$id"
}
if [[ -s $D/submissions.log ]]; then
  echo "Prior submissions recorded in $D/submissions.log. Inspect their state before submitting again." >&2
  exit 1
fi
stage=$D/open_v3/stage.sh
fetch=$(submit ov-fetch cpu --cpus-per-task=2 --mem=8G --time=08:00:00 "$D/stage.sbatch" "$stage" fetch)
build=$(submit ov-build cpu --cpus-per-task=4 --mem=24G --time=03:00:00 --array=0-25%8 --dependency="afterok:$fetch" "$D/stage.sbatch" "$stage" build)
assemble=$(submit ov-assemble cpu --cpus-per-task=4 --mem=48G --time=02:00:00 --dependency="afterok:$build" "$D/stage.sbatch" "$stage" assemble)
for encoder in base so400m; do
  time=10:00:00
  [[ $encoder == base ]] || time=2-00:00:00
  extract=$(submit "ov-$encoder" gpu --cpus-per-task=8 --mem=32G --time="$time" --dependency="afterok:$assemble" "$D/features.sbatch" "$V" "$encoder")
  submit "ov-loto-$encoder" cpu --cpus-per-task=6 --mem=120G --time=2-00:00:00 --dependency="afterok:$extract" "$D/loto.sbatch" "$V" "$encoder"
done
squeue -u "$USER"
