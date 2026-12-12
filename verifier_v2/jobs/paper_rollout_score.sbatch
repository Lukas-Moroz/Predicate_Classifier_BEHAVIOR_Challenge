#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1 mode=$2
cd "$V/rollout_eval"
name=paper_sel9_sel12
oracle=scores/oracle_${name}_v3joint_thrv2
detector=scores/detector_${name}_v3joint_thrv2
head=heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt
run=${SLURM_JOB_ID:?}-${SLURM_RESTART_COUNT:-0}

score() {
    local table=$1 result=$2 hash features attempt
    if [[ ! -e $result ]]; then
        hash=$(sha256sum "$table/samples.parquet")
        features=features/${hash:0:16}_vis
        [[ -s $features/DONE.json && -s $features/features.pt ]]
        attempt=$result.attempt-$run
        bash pyrun.sh score_rollouts.py --table "$table" --features "$features" \
            --head "$head" --threshold-rule v2 --out "$attempt"
        sha256sum "$head" "$table/manifest.json" "$features/DONE.json" > "$attempt/inputs.sha256"
        mv -T "$attempt" "$result"
    fi
    [[ -s $result/per_frame.parquet && -s $result/aggregate.json ]]
}

case "$mode" in
    oracle)
        score "tables/oracle_$name" "$oracle"
        report=SCORES_V3_oracle_${name}.md
        options=()
        ;;
    paired)
        [[ -s $oracle/per_frame.parquet ]]
        score "tables/detector_$name" "$detector"
        report=SCORES_V3_oracle_${name}_detector.md
        options=(--detector "$detector")
        ;;
    *) exit 2 ;;
esac
if [[ ! -e $report ]]; then
    tmp=$report.$run.tmp
    bash pyrun.sh report_v3.py --scores "$oracle" "${options[@]}" --out "$tmp"
    mv -T "$tmp" "$report"
fi
