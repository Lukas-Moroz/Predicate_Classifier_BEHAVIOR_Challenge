#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/submit_common.sh"
[[ $# == 0 && -s $jobs/paper_rollout_sel9_sel12.tsv ]]
E=$V/rollout_eval
[[ ! -e $E/tables/oracle_paper_sel9_sel12 && ! -e $E/tables/detector_paper_sel9_sel12 ]]
submission_start PHASE3_paper_rollouts
after() { printf '%s\n' "--dependency=afterok:$1" "--kill-on-invalid-dep=yes"; }
table=$(submit paper-roll-table cpu --time=02:00:00 --cpus-per-task=4 --mem=24G \
    "$jobs/paper_rollout_table.sbatch" "$V")
oracle=$(submit paper-roll-oracle-feat gpu --time=04:00:00 --cpus-per-task=8 --mem=32G \
    $(after "$table") "$E/extract.sbatch" "$E/tables/oracle_paper_sel9_sel12/samples.parquet")
oracle_score=$(submit paper-roll-oracle-score cpu --time=01:00:00 --cpus-per-task=4 --mem=24G \
    $(after "$oracle") "$jobs/paper_rollout_score.sbatch" "$V" oracle)
detect=$(submit paper-roll-detect gpu --time=08:00:00 --cpus-per-task=8 --mem=32G \
    $(after "$table") --export="ALL,TABLE=$E/tables/oracle_paper_sel9_sel12" "$E/detect.sbatch")
det_features=$(submit paper-roll-detector-feat gpu --time=04:00:00 --cpus-per-task=8 --mem=32G \
    $(after "$detect") "$E/extract.sbatch" "$E/tables/detector_paper_sel9_sel12/samples.parquet")
submit paper-roll-paired-score cpu --time=01:00:00 --cpus-per-task=4 --mem=24G \
    $(after "$oracle_score:$det_features") "$jobs/paper_rollout_score.sbatch" "$V" paired
squeue -u "$USER"
