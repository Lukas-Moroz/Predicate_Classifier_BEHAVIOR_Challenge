#!/bin/bash
# DRAFT, UNSUBMITTED, GPU-UNTESTED (Claude, 2026-12-01). Contact replay of tasks 85 and 70 for ontop/inside/nextto/touching/under.
# One array task per line of tasks70_85_episodes.txt ("TASK RAW_HDF5", 12 lines, 0-indexed; 4 episodes of task 85, 8 of task 70).
# Submit from verifier_v2/data_relational:  sbatch replay_relations_tasks_array.sbatch
# Wraps replay_relations_task.sbatch (restart-safe: -r<N> dirs, resumes from the latest relations.incomplete.jsonl), run dirs replay-task<T>-<jobid>[-r<N>].
#SBATCH --job-name=relational-replay-tasks
#SBATCH --partition=kill-shared
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --array=0-11%2
#SBATCH --output=%x-%A_%a.log
#SBATCH --open-mode=append

set -euo pipefail
work="$(realpath "${SLURM_SUBMIT_DIR:?submit from verifier_v2/data_relational}")"
read -r task raw < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$work/tasks70_85_episodes.txt")
[[ -n "${raw:-}" ]] || { echo "No episode for array index $SLURM_ARRAY_TASK_ID" >&2; exit 1; }
printf 'Array task %s -> task %s %s\n' "$SLURM_ARRAY_TASK_ID" "$task" "$raw"
exec bash "$work/replay_relations_task.sbatch" "$task" "$work/$raw"
