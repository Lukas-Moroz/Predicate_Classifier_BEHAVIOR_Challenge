#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1
cd "$V/rollout_eval"
dest=tables/oracle_paper_sel9_sel12
cohort=$V/jobs/paper_rollout_sel9_sel12.tsv
exec 8>"$dest.lock"
flock -n 8
[[ ! -s $dest/manifest.json ]] || exit 0
[[ ! -e $dest ]]
mapfile -t episodes < <(awk -F '\t' 'NR > 1 {print $1 "/" $2}' "$cohort")
[[ ${#episodes[@]} == 39 ]]
for episode in "${episodes[@]}"; do
    run=${episode%/*}
    name=${episode#*/}
    [[ -s "$V/rollout/runs/$run/shadow/$name/DONE" ]]
done
attempt=$dest.attempt-${SLURM_JOB_ID:?}-${SLURM_RESTART_COUNT:-0}
bash pyrun.sh build_tables.py --out "$attempt" --only "${episodes[@]}"
bash pyrun.sh -c '
import pandas as pd
import sys
expected = pd.read_csv(sys.argv[1], sep="\t")
actual = pd.read_parquet(sys.argv[2] + "/episodes.parquet")
old = pd.read_parquet("tables/oracle_v3/episodes.parquet", columns=["run", "episode", "task", "instance_id"])
key = ["run", "episode"]
assert len(expected) == len(actual) == 39 and actual.done.all()
assert not actual.duplicated(key).any()
assert actual.merge(expected, on=key + ["task", "instance_id"]).shape[0] == 39
assert actual.merge(old, on=key).empty
assert actual.merge(old[["task", "instance_id"]].drop_duplicates(), on=["task", "instance_id"]).shape[0] == 39
' "$cohort" "$attempt"
cp "$cohort" "$attempt/cohort.tsv"
sha256sum "$cohort" build_tables.py > "$attempt/inputs.sha256"
mv -T "$attempt" "$dest"
