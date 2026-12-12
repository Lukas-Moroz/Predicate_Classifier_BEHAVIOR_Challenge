#!/bin/bash
# Pilot (15691821, episode 0010 resume) completed and its relations.jsonl was verified 2026-11-30 (see CLAUDE_NOTES.md). The array itself is UNSUBMITTED and fresh-from-row-0 runs are untested on GPU.
# One array task per remaining Task 67 episode (task67_episodes.txt, 7 lines, 0-indexed). Episode 0010 is excluded.
# Submit from verifier_v2/data_relational:  sbatch replay_relations_array.sbatch
# Each task runs the unchanged replay_relations.sbatch on its episode from row 0 (no resume prefix), so restart
# handling (-r<N> dirs, resume from relations.incomplete.jsonl) is inherited. Run dir: replay-<ArrayJobID_TaskID-derived SLURM_JOB_ID>.
# Dependencies on the pilot being clean: Vulkan-crash behavior and the physics-only mode have not been shown on a full episode.
#SBATCH --job-name=relational-replay
#SBATCH --partition=kill-shared
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --array=0-6%2
#SBATCH --output=%x-%A_%a.log
#SBATCH --open-mode=append

set -euo pipefail
work="$(realpath "${SLURM_SUBMIT_DIR:?submit from verifier_v2/data_relational}")"
raw="$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$work/task67_episodes.txt")"
[[ -n "$raw" ]] || { echo "No episode for array index $SLURM_ARRAY_TASK_ID" >&2; exit 1; }
printf 'Array task %s -> %s\n' "$SLURM_ARRAY_TASK_ID" "$raw"
exec bash "$work/replay_relations.sbatch" "$work/$raw"
