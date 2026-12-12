#!/usr/bin/env bash
# Source from a launcher. Keep the ledger across retries and requeues.
jobs=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
V=$(dirname "$jobs")
unset APPTAINER_BIND SINGULARITY_BIND

submission_start() {
    local phase=$1
    command -v sbatch >/dev/null
    ledger=$jobs/$phase.submissions.log
    exec 9>"$ledger.lock"
    flock -n 9 || { echo "Another $phase launcher is active." >&2; exit 1; }
    if [[ -s $ledger ]]; then
        echo "Prior submissions recorded in $ledger. Inspect them before retrying." >&2
        exit 1
    fi
    mkdir -p "$jobs/logs"
}

submit() {
    local name=$1 kind=$2 id
    shift 2
    local -a args=(--parsable --requeue --open-mode=append --job-name="$name"
                   --output="$jobs/logs/%x-%j.log")
    if [[ $kind == gpu ]]; then
        args+=(--partition=gpu,kill-shared --gres=gpu:NV-RTX5000:1)
        id=$(sbatch "${args[@]}" --account=uh "$@" || sbatch "${args[@]}" "$@") || return
    else
        id=$(sbatch "${args[@]}" --partition=shared,kill-shared "$@") || return
    fi
    id=${id%%;*}
    [[ $id =~ ^[0-9]+$ ]] || { echo "Unexpected Slurm job ID: $id" >&2; return 1; }
    printf '%s %s\n' "$name" "$id" | tee -a "$ledger" >&2
    printf '%s\n' "$id"
}
