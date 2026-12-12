#!/usr/bin/env bash
# Local fixture. sbatch, squeue and sacct below are stubs only.
set -euo pipefail
J=$(cd "$(dirname "$0")/.." && pwd -P)
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
mkdir -p "$fixture"/{bin,v/jobs,v/rollout_eval}
cp "$J"/*.sh "$J"/*.sbatch "$J"/phase2_open_tasks.txt "$fixture/v/jobs/"
touch "$fixture/v/rollout_eval/"{detect,extract}.sbatch
cat > "$fixture/bin/sbatch" <<'SH'
#!/usr/bin/env bash
set -eu
id=$(wc -l < "$MOCK_SUBMISSIONS")
printf '%q ' "$@" >> "$MOCK_SUBMISSIONS"
printf '\n' >> "$MOCK_SUBMISSIONS"
printf '%s;mock\n' "$((900001 + id))"
SH
cat > "$fixture/bin/sacct" <<'SH'
#!/usr/bin/env bash
printf '15719956_25|ov-build|FAILED|1:0|00:40:00\n15719957|ov-assemble|PENDING|0:0|00:00:00\n15719964|roll-detect|TIMEOUT|0:0|06:00:00\n'
SH
cat > "$fixture/bin/squeue" <<'SH'
#!/usr/bin/env bash
echo 'mock squeue'
SH
chmod +x "$fixture/bin/"*
export MOCK_SUBMISSIONS=$fixture/mock_submissions PATH="$fixture/bin:$PATH"
: > "$MOCK_SUBMISSIONS"
test "$(command -v sbatch)" = "$fixture/bin/sbatch"
bash "$fixture/v/jobs/PHASE0_fix.sh"
expected=3
[[ ! -e $J/open33_work/READY_TO_QUEUE ]] || expected=8
[[ $(wc -l < "$MOCK_SUBMISSIONS") -eq $expected ]]
grep -q -- '--dependency=afterok:900001' "$MOCK_SUBMISSIONS"
if bash "$fixture/v/jobs/PHASE0_fix.sh"; then exit 1; fi
: > "$MOCK_SUBMISSIONS"
bash "$fixture/v/jobs/PHASE2_expand.sh"
[[ $(wc -l < "$MOCK_SUBMISSIONS") -eq 3 ]]
grep -q -- '--array=0-7%4' "$MOCK_SUBMISSIONS"
grep -q -- '--array=0-7%3' "$MOCK_SUBMISSIONS"
if bash "$fixture/v/jobs/PHASE2_expand.sh"; then exit 1; fi
echo 'Mock dependency and duplicate-submission checks passed.'
