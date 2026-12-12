#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/submit_common.sh"
ids=15719955,15719956,15719957,15719958,15719959,15719960,15719961,15716461,15716462,15711146,15711147,15711148,15711149,15711150,15711151,15711152,15711153,15719962,15719963,15719964,15719965,15719966,15719967,15719968,15719969,15719970,15719971,15719972,15719973
accounting=$(sacct -X -n -P -j "$ids" -o JobID,JobName,State,ExitCode,Elapsed)
printf '%s\n' "$accounting"
is_state() { awk -F'|' -v ids="$1" -v state="$2" '$1 ~ ids && $3 ~ state { seen=1 } END { exit !seen }' <<< "$accounting"; }

case ${1:-} in
    --status) [[ $# == 1 ]] ;;
    --open33)
        [[ $# == 2 && -f $2 ]]
        asset=$(realpath -e "$2")
        reference=9ccd8f7929dd6f8c99bcd03ef0659ddc
        printf '%s  %s\n' "$reference" "$asset" | md5sum -c -
        [[ ! -e $V/overnight/open_v3/work/READY && ! -e $jobs/open33_work/work/READY ]]
        is_state '^15719956(_25)?$' '^(FAILED|CANCELLED|TIMEOUT|OUT_OF_MEMORY)'
        ! is_state '^15719957$' '^(RUNNING|COMPLETING|COMPLETED)$'
        submission_start PHASE0_open33
        cd "$V"
        repair=$(submit p0-open33-repair cpu --time=05:00:00 --cpus-per-task=4 --mem=48G \
            "$jobs/phase0_open33.sbatch" "$V" "$asset")
        samples=$jobs/open33_work/work/samples_v3.parquet
        for encoder in base so400m; do
            out=$jobs/open33_work/$encoder
            time=10:00:00
            [[ $encoder == base ]] || time=2-00:00:00
            extract=$(submit "p0-open33-$encoder" gpu --time="$time" --cpus-per-task=8 --mem=32G \
                --dependency="afterok:$repair" "$jobs/dataset_features.sbatch" "$V" "$encoder" "$samples" "$out" open_repair)
            submit "p0-open33-loto-$encoder" cpu --time=2-00:00:00 --cpus-per-task=6 --mem=120G \
                --dependency="afterok:$extract" "$jobs/dataset_loto.sbatch" "$V" "$samples" "$out" open_repair
        done
        ;;
    '')
        [[ $# == 0 ]]
        submission_start PHASE0
        R=$V/rollout_eval
        if [[ ! -e $R/tables/detector_v3/samples.parquet && ! -e $R/scores/detector_v3_v3joint_thrv2 ]] &&
           is_state '^15719964$' '^TIMEOUT$' &&
           ! is_state '^(15719965|15719967)$' '^(RUNNING|COMPLETING|COMPLETED)$'; then
            cd "$R"
            detect=$(submit p0-det-v3 gpu --time=06:00:00 --cpus-per-task=8 --mem=32G \
                --export=ALL,TABLE="$R/tables/oracle_v3" "$R/detect.sbatch")
            embed=$(submit p0-det-v3-features gpu --time=04:00:00 --cpus-per-task=8 --mem=32G \
                --dependency="afterok:$detect" "$R/extract.sbatch" tables/detector_v3/samples.parquet)
            submit p0-det-v3-score cpu --time=02:00:00 --cpus-per-task=4 --mem=24G \
                --dependency="afterok:$embed" "$jobs/phase0_detector_score.sbatch" "$V"
        else
            echo "Detector v3 retry skipped. Inspect existing outputs and Slurm accounting." >&2
        fi
        echo "OPEN task 33 needs a USD matching its recording. See jobs/STATUS_2026-12-02.md." >&2
        ;;
    *) exit 2 ;;
esac
squeue -u "$USER"
