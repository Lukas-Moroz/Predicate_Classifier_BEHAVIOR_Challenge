#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1
cd "$V/rollout_eval"
table=tables/detector_v3
out=scores/detector_v3_v3joint_thrv2
head=heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt
hash=$(sha256sum "$table/samples.parquet")
features=features/${hash:0:16}_vis
[[ -s $features/DONE.json && -s $features/features.pt ]]
if [[ ! -e $out ]]; then
    # Publish only after scoring succeeds, preserving interrupted attempts.
    attempt=$out.attempt-${SLURM_JOB_ID:?}-${SLURM_RESTART_COUNT:-0}
    bash pyrun.sh score_rollouts.py --table "$table" --features "$features" \
        --head "$head" --threshold-rule v2 --out "$attempt"
    mv -T "$attempt" "$out"
fi
[[ -s $out/per_frame.parquet && -s $out/aggregate.json ]]
report=SCORES_V3_oracle_v3_detector_v3.md
if [[ ! -e $report ]]; then
    tmp=$report.${SLURM_JOB_ID:?}.${SLURM_RESTART_COUNT:-0}.tmp
    bash pyrun.sh report_v3.py --scores scores/oracle_v3_v3joint_thrv2 \
        --detector "$out" --out "$tmp"
    mv -T "$tmp" "$report"
fi
