#!/bin/bash
# CPU dry run of everything checkable without a GPU. Writes dryrun/DRYRUN.log. Safe to re-run (old output kept).
#   bash /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/dryrun/run_dryrun.sh
set -u
S=/mnt/lustre/koa/scratch/lmoroz/og
ROLL=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
LOG=$ROLL/dryrun/DRYRUN.log
[ -f "$LOG" ] && mv "$LOG" "$LOG.old-$(date -u +%Y%m%dT%H%M%S)"
exec > >(tee "$LOG") 2>&1
unset APPTAINER_BIND SINGULARITY_BIND
echo "=== shadow dry run $(date -u) on $(hostname -s) (CPU only) ==="
echo "--- 1. bash -n"
for f in "$ROLL"/run_shadow.sh "$ROLL"/serve_shadow.sh "$ROLL"/shadow.sbatch "$ROLL"/dryrun/run_dryrun.sh; do
    bash -n "$f" && echo "ok  $f" || echo "FAIL $f"
done
echo "--- 2. serve overlay: team's 50 entries verbatim + task 67"
python3 - "$ROLL" <<'PY'
import json, sys
a = json.load(open('/mnt/lustre/koa/scratch/lmoroz/og/pi05/openpi-comet-b1k/scripts/task_mapping.json'))
b = json.load(open(sys.argv[1] + '/serve_overlay/scripts/task_mapping.json'))
print('identical team entries:', all(a[k] == b[k] for k in a), len(a), '| added:', sorted(set(b) - set(a)))
PY
echo "(server-side prompt load verified separately on CPU: dryrun/server_prompt_check.log)"
echo "--- 3. diff team serve.sh vs serve_shadow.sh (expected: cwd + writable caches only)"
diff <(grep -v '^#' $S/pi05/serve.sh) <(grep -v '^#' "$ROLL/serve_shadow.sh")
echo "--- 4. run_shadow.sh DRY_RUN=1 (static checks + exact commands)"
DRY_RUN=1 OUT="$ROLL/dryrun/out_runner" bash "$ROLL/run_shadow.sh"; echo "exit $?"
echo "--- 5. logger + patch tests inside behavior.sif (no --nv)"
mkdir -p "$ROLL/runtime/dryrun_home"
apptainer exec --writable-tmpfs --home "$ROLL/runtime/dryrun_home" -B "$S:$S:ro" -B "$ROLL" -B "$S/data:/data" -B "$S/src:/behavior-src" \
    --env PYTHONNOUSERSITE=1 --env PYTHONDONTWRITEBYTECODE=1 --env OMNIGIBSON_HEADLESS=1 --env OMNI_KIT_ACCEPT_EULA=YES \
    "$S/behavior.sif" /opt/conda/envs/behavior/bin/python -u "$ROLL/dryrun/test_logger.py" 2>&1 | grep -v "^\s*$" | grep -v "^INFO:    Cleanup error"
echo "=== end $(date -u) ==="
