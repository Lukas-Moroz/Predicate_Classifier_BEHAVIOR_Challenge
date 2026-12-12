#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/submit_common.sh"
state=(toggled_on:0 toggled_on:30 toggled_on:66 toggled_on:70 toggled_on:77 toggled_on:92 frozen:47 frozen:70)
root=$jobs/phase2_work
phase=${1:---proof}
if (( $# )); then shift; fi

array() { echo "0-$(($1 - 1))%$2"; }
open_entries() { awk '/^[a-z_]+:[0-9]+$/' "$jobs/phase2_open_tasks.txt"; }
receipt() { sha256sum "$@" | sha256sum | cut -c1-12; }
artifacts() {
    local stage=$1 entry kind task
    shift
    (( $# ))
    for entry in "$@"; do
        [[ $entry =~ ^[a-z_]+:[0-9]{1,2}$ ]]
        IFS=: read -r kind task <<< "$entry"
        if [[ $stage == batch ]]; then
            local approved
            approved=$(cat "$root/open_approvals/$kind.txt")
            [[ $approved =~ ^[0-9]{1,2}$ &&
                -s $jobs/open-proof-$approved-$kind/contact.png &&
                -f $jobs/open-proof-$approved-$kind/READY ]]
        fi
    done
}

case "$phase" in
    --proof)
        [[ $# == 0 ]]
        submission_start PHASE2_proof
        mapfile -t opens < <(open_entries)
        submit p2-open-proof cpu --array="$(array "${#opens[@]}" 4)" --time=03:00:00 --cpus-per-task=4 --mem=24G \
            "$jobs/phase2_open.sbatch" "$V" proof "${opens[@]}"
        submit p2-state-proof cpu --array="$(array "${#state[@]}" 3)" --time=02:00:00 --cpus-per-task=2 --mem=16G \
            "$jobs/phase2_toggle.sbatch" "$V" proof "${state[@]}"
        submit p2-replay-plan cpu --time=00:30:00 --cpus-per-task=1 --mem=4G "$jobs/phase2_replay_audit.sbatch" "$V"
        ;;
    --compare-open)
        [[ $# == 0 ]]
        open=$V/overnight
        if [[ ! -f $open/open_v3/work/READY ]]; then open=$jobs/open33_work; fi
        bash "$jobs/behavior_cpu.sh" "$open" "$jobs/phase2_open_compare.py" "$open"
        exit 0 ;;
    --open-proof|--open-batch)
        stage=${phase#--open-}
        artifacts "$stage" "$@"
        tag=$(printf '%s\n' "$@" | sort -u | sha256sum | cut -c1-12)
        submission_start "PHASE2_open_$stage-$tag"
        submit "p2-open-$stage" cpu --array="$(array "$#" 4)" --time=05:00:00 --cpus-per-task=4 --mem=24G \
            "$jobs/phase2_open.sbatch" "$V" "$stage" "$@"
        ;;
    --state-batch)
        (( $# )) || set -- "${state[@]}"
        for choice in "$@"; do
            IFS=: read -r predicate task <<< "$choice"
            proof=$root/state/proof/$predicate/$task
            [[ " ${state[*]} " == *" $choice "* && -s $proof/contact.png && -f $proof/READY ]]
        done
        tag=$(printf '%s\n' "$@" | sort -u | sha256sum | cut -c1-12)
        submission_start "PHASE2_state-$tag"
        submit p2-state-batch cpu --array="$(array "$#" 3)" --time=05:00:00 --cpus-per-task=4 --mem=24G \
            "$jobs/phase2_toggle.sbatch" "$V" batch "$@"
        ;;
    --replay-proof|--replay-batch)
        stage=${phase#--replay-}
        (( $# ))
        declare -A stems
        for manifest in "$@"; do
            [[ $manifest == /*.json && -s $manifest ]]
            name=$(basename "$manifest" .json)
            [[ ! -v stems[$name] ]]
            stems[$name]=1
            if [[ $stage == batch ]]; then
                proof=$(sed -n '1p' "${manifest%.json}.proof")
                [[ "$proof" == "$root/relational/proof/"*/build/contact.png && -s $proof &&
                    -f $(dirname "$proof")/READY ]]
            fi
        done
        tag=$(receipt "$@")
        submission_start "PHASE2_replay_$stage-$tag"
        indices=$(array "$#" 2)
        check=$(submit p2-replay-check cpu --array="$indices" --time=00:30:00 --cpus-per-task=2 --mem=8G \
            "$jobs/phase2_replay.sbatch" "$V" check "$@")
        replay=$(submit "p2-replay-$stage" gpu --array="$indices" --time=04:00:00 --cpus-per-task=8 --mem=32G \
            --dependency="afterok:$check" "$jobs/phase2_replay.sbatch" "$V" "$stage" "$@")
        submit "p2-rel-build-$stage" cpu --array="$indices" --time=02:00:00 --cpus-per-task=4 --mem=24G \
            --dependency="afterok:$replay" "$jobs/phase2_relation_build.sbatch" "$V" "$stage" "$@"
        ;;
    --joint)
        [[ $# == 1 && $1 == /* && -s $1 ]]
        pool=$V/data_all_v1
        [[ ! -f $pool/READY ]]
        submission_start PHASE2_joint
        merged=$(submit p2-joint-pool cpu --time=04:00:00 --cpus-per-task=4 --mem=64G \
            "$jobs/phase2_merge.sbatch" "$V" "$1")
        previous=$merged
        for encoder in base so400m; do
            features=$(submit "p2-joint-$encoder" gpu --time=2-00:00:00 --cpus-per-task=8 --mem=32G \
                --dependency="afterok:$previous" "$jobs/dataset_features.sbatch" "$V" "$encoder" \
                "$pool/samples.parquet" "$pool/$encoder" joint)
            submit "p2-joint-loto-$encoder" cpu --time=2-00:00:00 --cpus-per-task=6 --mem=120G \
                --dependency="afterok:$features" "$jobs/dataset_loto.sbatch" "$V" \
                "$pool/samples.parquet" "$pool/$encoder" joint
            previous=$features
        done
        ;;
    --finetune)
        [[ $# == 0 && -f $V/data_all_v1/base/loto/READY && -f $V/data_all_v1/so400m/loto/READY ]]
        n=$(sed -n '/"folds": \[/,/^  \],/p' "$V/data_all_v1/base/loto/strict.json" | awk '/^  \],/{exit} /^    [0-9]+,?$/{n++} END{print n+0}')
        (( n >= 2 && n <= 86 ))
        submission_start PHASE2_finetune
        cache=$(submit p2-ft-cache cpu --time=06:00:00 --cpus-per-task=8 --mem=32G "$jobs/phase2_finetune.sbatch" "$V" cache)
        baseline=$(submit p2-ft-baseline cpu --time=04:00:00 --cpus-per-task=4 --mem=64G --array="$(array "$n" 4)" \
            --dependency="afterok:$cache" "$jobs/phase2_finetune.sbatch" "$V" baseline)
        smoke=$(submit p2-ft-smoke gpu --time=01:00:00 --cpus-per-task=6 --mem=32G \
            --dependency="afterok:$baseline" "$jobs/phase2_finetune.sbatch" "$V" smoke)
        training=$(submit p2-ft-train gpu --time=12:00:00 --cpus-per-task=8 --mem=32G --array="$(array "$n" 4)" \
            --dependency="afterok:$smoke" "$jobs/phase2_finetune.sbatch" "$V" train)
        submit p2-ft-report cpu --time=02:00:00 --cpus-per-task=4 --mem=48G --dependency="afterok:$training" \
            "$jobs/phase2_finetune.sbatch" "$V" strict
        ;;
    *) echo "See jobs/PHASE2_expand.md and jobs/PHASE2_RUNBOOK.md." >&2; exit 2 ;;
esac
squeue -u "$USER"
