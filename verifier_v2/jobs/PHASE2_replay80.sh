#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/submit_common.sh"
case "${1:-}" in
    "")
        [[ $# == 0 ]]
        submission_start PHASE2_replay80
        ;;
    --retry)
        [[ $# == 1 ]]
        read -r _ failed_stage < "$jobs/PHASE2_replay80.submissions.log"
        [[ $failed_stage =~ ^[0-9]+$ ]]
        accounting=$(sacct -X -n -P -j "$failed_stage" -o JobID,State)
        if ! [[ $accounting =~ ^$failed_stage\|(FAILED|TIMEOUT|NODE_FAIL|OUT_OF_MEMORY)$ ]]; then
            printf 'Expected a failed staging allocation. Accounting returned: %s\n' "$accounting" >&2
            exit 1
        fi
        submission_start PHASE2_replay80_retry
        ;;
    *)
        echo "Usage: bash PHASE2_replay80.sh [--retry]" >&2
        exit 2
        ;;
esac
request=$jobs/phase2_work/replay80/task80_ep00800010.json
stage=$(submit p2-replay80-stage cpu --time=01:00:00 --cpus-per-task=2 --mem=8G \
    "$jobs/phase2_replay80_stage.sbatch" "$V" "$request")
check=$(submit p2-replay80-check cpu --array=0 --time=00:30:00 --cpus-per-task=2 --mem=8G \
    --dependency="afterok:$stage" "$jobs/phase2_replay.sbatch" "$V" check "$request")
replay=$(submit p2-replay80-proof gpu --array=0 --time=04:00:00 --cpus-per-task=8 --mem=32G \
    --dependency="afterok:$check" "$jobs/phase2_replay.sbatch" "$V" proof "$request")
submit p2-replay80-crops cpu --array=0 --time=02:00:00 --cpus-per-task=4 --mem=24G \
    --dependency="afterok:$replay" "$jobs/phase2_relation_build.sbatch" "$V" proof "$request"
squeue -u "$USER"
