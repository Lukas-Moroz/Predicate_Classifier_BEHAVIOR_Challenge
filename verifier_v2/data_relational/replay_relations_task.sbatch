#!/bin/bash
# DERIVED FROM replay_relations.sbatch (Task 67) by Claude 2026-12-01 for tasks 70 and 85. UNTESTED on GPU; CPU check mode tested.
# Usage: sbatch replay_relations_task.sbatch TASK RAW_HDF5 [RESUME_JSONL]   (REPLAY_CPU_CHECK=1 for the CPU-only plan check)
#SBATCH --job-name=relational-replay-task
#SBATCH --partition=kill-shared
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=%x-%j.log
#SBATCH --open-mode=append

set -euo pipefail
# Desktop-container leftovers break apptainer --nv (og/HANDOFF.md); Isaac Sim needs EULA accepted headless.
unset APPTAINER_BIND SINGULARITY_BIND
# Submit from verifier_v2/data_relational so scheduler output stays here.
work="$(realpath "${SLURM_SUBMIT_DIR:?submit from verifier_v2/data_relational}")"
repo="$(realpath "$work/../../..")"
image=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
assets=/mnt/lustre/koa/scratch/lmoroz/og/data
task="${1:?usage: replay_relations_task.sbatch TASK RAW_HDF5 [RESUME_JSONL]}"
raw="$(realpath -e "${2:?raw hdf5}")"
git -C "$repo" diff --quiet c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3 -- OmniGibson bddl3
if ! command -v apptainer >/dev/null 2>&1; then
    module load tools/Singularity/latest
fi
base="$work/replay-task${task}-${SLURM_JOB_ID:?}"
restart="${SLURM_RESTART_COUNT:-0}"
run="$base"
resume="${3:-}"
if (( restart > 0 )); then
    run="$base-r$restart"
    for (( previous=restart - 1; previous >= 0; previous-- )); do
        prefix_dir="$base"
        if (( previous > 0 )); then
            prefix_dir="$base-r$previous"
        fi
        if [[ -s "$prefix_dir/results/relations.jsonl" ]]; then
            printf 'Replay already finalized at %s\n' "$prefix_dir/results/relations.jsonl"
            exit 0
        fi
        if [[ -s "$prefix_dir/results/relations.incomplete.jsonl" ]]; then
            resume="$prefix_dir/results/relations.incomplete.jsonl"
            break
        fi
    done
fi
# Claim an attempt atomically, with independent writable state for each restart.
mkdir "$run"
mkdir -p "$run/home" "$run/tmp" "$run/appdata"
git -C "$repo" rev-parse HEAD > "$run/git-head.txt"
sha256sum "$raw" "$work/replay_relations_task.py" "$work/replay_relations_task.sbatch" > "$run/inputs.sha256"
apptainer inspect --json "$image" > "$run/container.json"
archive=behavior-1k-assets-3.7.2rc1
snapshot="$work/feasibility_assets"
versions="$work/../data/raw/asset_versions"
object_root=/behavior-data/behavior-1k-assets/objects
# Recordings made with assets 3.7.2rc1 need the archived USDs of the replayed objects (checksum-checked at launch).
# Task 85 records assets 3.9.0rc9; the installed KOA assets already match its objects, so it needs no binds.
geometry_binds=()
case "$task" in
    70)
        geometry_binds=(
            --bind "$snapshot/${archive}__kkmkbd.encrypted.usd:$object_root/plate/kkmkbd/usd/kkmkbd.encrypted.usd:ro"
            --bind "$snapshot/${archive}__iuuyre.encrypted.usd:$object_root/chicken_breast/iuuyre/usd/iuuyre.encrypted.usd:ro"
            --bind "$versions/${archive}__hjjxmi.encrypted.usd:$object_root/microwave/hjjxmi/usd/hjjxmi.encrypted.usd:ro"
        ) ;;
    85) ;;
    *) echo "No asset plan for task $task" >&2; exit 2 ;;
esac
launch=()
extra_args=()
resume_bind=()
if [[ -n "$resume" ]]; then
    resume="$(realpath -e "$resume")"
    resume_bind=(--bind "$resume:/resume.jsonl:ro")
    extra_args+=(--resume-from /resume.jsonl --resume-source "$resume")
    previous_inputs="$(dirname "$(dirname "$resume")")/inputs.sha256"
    if [[ -f "$previous_inputs" ]]; then
        read -r previous_raw_hash _ < "$previous_inputs"
        extra_args+=(--legacy-resume-sha256 "$previous_raw_hash")
    fi
    printf 'Resume source %s\n' "$resume"
fi
if [[ "${REPLAY_CPU_CHECK:-0}" == 1 ]]; then
    extra_args+=(--check --asset-root /behavior-data)
else
    nvidia-smi
    launch=(--nv)
fi
apptainer exec "${launch[@]}" --cleanenv --writable-tmpfs --env OMNI_KIT_ACCEPT_EULA=YES --home "$run/home" --pwd /job \
    --bind "$repo:/checkout:ro" --bind "$run:/job:rw" --bind "$assets:/behavior-data:ro" "${geometry_binds[@]}" \
    --bind "$raw:/recording.hdf5:ro" "${resume_bind[@]}" --env PYTHONNOUSERSITE=1 --env OMNIGIBSON_HEADLESS=1 \
    --env OMNIGIBSON_DATA_PATH=/behavior-data --env OMNIGIBSON_APPDATA_PATH=/job/appdata \
    --env TMPDIR=/job/tmp --env PYTHONPATH=/checkout/OmniGibson:/checkout/bddl3 \
    "$image" /opt/conda/envs/behavior/bin/python -Bu \
    /checkout/predicate_classifier/verifier_v2/data_relational/replay_relations_task.py /recording.hdf5 /job/results --task "$task" "${extra_args[@]}"
