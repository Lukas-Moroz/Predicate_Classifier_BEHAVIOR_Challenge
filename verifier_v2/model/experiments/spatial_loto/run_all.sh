#!/bin/bash
# Usage: bash run_all.sh <encoder-tag|base|so400m> [--no-wait]
#   1. waits (poll every 60 s, up to WAIT_HOURS, default 24) for DONE.json in the three feature dirs of that encoder,
#   2. LOTO run (resumable; 50 configs x 11 folds), 3. select, 4. compare (all tags that have a selection.json).
# Env: WORKERS (default 4) THREADS (default 3; keep 3 for numerical reproducibility) ONLY (config-id regex) ALLOW_PARTIAL=1
# Real runs only (full feature dirs). Output: runs/<tag>/, logs/run_<tag>_<time>.log, compare/.
set -euo pipefail
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto
FEAT=$EXP/../spatial/features
case "${1:?encoder tag}" in
  base|siglip-base-p16-384) TAG=siglip-base-p16-384 ;;
  so400m|siglip-so400m-p14-384) TAG=siglip-so400m-p14-384 ;;
  *) echo "unknown encoder tag $1" >&2; exit 2 ;;
esac
SHAS=(9fef69e4b599e892 c35f132610185082 6ef453ca33781003)
LOG=$EXP/logs/run_${TAG}_$(date +%Y%m%dT%H%M%S).log
mkdir -p "$EXP/logs"
exec > >(tee -a "$LOG") 2>&1
echo "run_all $TAG on $(hostname) $(date -Is); avx2 flags: $(grep -c avx2 /proc/cpuinfo)"
if [[ "${2:-}" != "--no-wait" ]]; then
  deadline=$(( $(date +%s) + ${WAIT_HOURS:-24} * 3600 ))
  while :; do
    missing=()
    for s in "${SHAS[@]}"; do [[ -f $FEAT/${TAG}_$s/DONE.json ]] || missing+=("${TAG}_$s"); done
    [[ ${#missing[@]} -eq 0 ]] && break
    [[ $(date +%s) -gt $deadline ]] && { echo "timeout waiting for: ${missing[*]}"; exit 3; }
    echo "$(date +%T) waiting for DONE.json: ${missing[*]}"; sleep 60
  done
fi
for s in "${SHAS[@]}"; do [[ -f $FEAT/${TAG}_$s/DONE.json ]] || { echo "missing $FEAT/${TAG}_$s/DONE.json"; exit 3; }; done
echo "all three DONE.json present"
# 'Illegal instruction' = this KOA CPU node lacks AVX2: just rerun the same command (resumable; finished fits are kept),
# on another node if it repeats (no per-node handling here).
run_py() { bash "$EXP/pyrun.sh" "$@"; }
EXTRA=()
[[ -n "${ONLY:-}" ]] && EXTRA+=(--only "$ONLY")
[[ -n "${ALLOW_PARTIAL:-}" ]] && EXTRA+=(--allow-partial)
run_py loto_spatial.py run --tag "$TAG" --workers "${WORKERS:-4}" --threads "${THREADS:-3}" "${EXTRA[@]}"
run_py loto_spatial.py select --tag "$TAG" "${EXTRA[@]}"
TAGS=()
for t in siglip-base-p16-384 siglip-so400m-p14-384; do [[ -f $EXP/runs/$t/selection.json ]] && TAGS+=("$t"); done
run_py compare.py --tags "${TAGS[@]}"
echo "done $(date -Is). Next (after BOTH encoders): bash final_m2.sh select ; then, once only: bash final_m2.sh final --i-confirm-m2"
