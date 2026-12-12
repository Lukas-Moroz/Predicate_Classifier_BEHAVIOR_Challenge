#!/usr/bin/env bash
# Reproduce the static BDDL goal-predicate coverage analysis inside the BEHAVIOR Apptainer image.
# CPU only. Does not launch OmniGibson, request a GPU, or generate rollouts.
#
# Usage:
#   predicate_classifier/bddl_predicate_coverage/run_analysis.sh [--overwrite] [--out-dir DIR] [--proposed a,b,c]
#
# Override paths with REPO=... SIF=... if needed. Outputs default to ./results next to this script.
set -euo pipefail

REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
SIF="${SIF:-/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif}"
CREPO=/workspace/BEHAVIOR-1K
HERE_REL=predicate_classifier/bddl_predicate_coverage

GIT_COMMIT="$(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo unknown)"
# Only tracked changes to the analysed inputs matter (this analysis directory itself is untracked).
if [ -n "$(git -C "$REPO" status --porcelain --untracked-files=no -- bddl3 docs/challenge/task_data.json 2>/dev/null)" ]; then
  GIT_DIRTY="bddl3_or_task_data_modified"
else
  GIT_DIRTY="clean"
fi

# Pass --out-dir through as a container path when it is relative to the repo.
ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --out-dir) ARGS+=("--out-dir" "$CREPO/$2"); shift 2 ;;
    *) ARGS+=("$1"); shift ;;
  esac
done

# PYTHONNOUSERSITE=1 keeps host ~/.local site-packages from shadowing the container's packages.
apptainer exec \
  --bind "$REPO:$CREPO" \
  --env PYTHONPATH="$CREPO/bddl3" \
  --env PYTHONNOUSERSITE=1 \
  "$SIF" \
  /opt/conda/envs/behavior/bin/python "$CREPO/$HERE_REL/analyze_predicate_coverage.py" \
  --repo-root "$CREPO" --git-commit "$GIT_COMMIT" --git-dirty "$GIT_DIRTY" ${ARGS[@]+"${ARGS[@]}"}
