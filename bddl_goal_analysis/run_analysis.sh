#!/usr/bin/env bash
# Reproduce the static BDDL goal-predicate analysis inside the BEHAVIOR Apptainer image.
# CPU only; does not launch OmniGibson.
#
# Usage:
#   predicate_classifier/bddl_goal_analysis/run_analysis.sh [--overwrite] [--out-dir DIR] [other script args]
#
# Override paths with REPO=... SIF=... if needed.
set -euo pipefail

REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
SIF="${SIF:-/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif}"
CREPO=/workspace/BEHAVIOR-1K

GIT_COMMIT="$(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo unknown)"
if [ -n "$(git -C "$REPO" status --porcelain --untracked-files=no 2>/dev/null)" ]; then GIT_DIRTY=yes; else GIT_DIRTY=no; fi

# PYTHONNOUSERSITE=1 keeps host ~/.local/lib/python3.11 packages from shadowing the container's.
apptainer exec \
  --bind "$REPO:$CREPO" \
  --env PYTHONPATH="$CREPO/bddl3" \
  --env PYTHONNOUSERSITE=1 \
  "$SIF" \
  /opt/conda/envs/behavior/bin/python "$CREPO/predicate_classifier/bddl_goal_analysis/analyze_goal_predicates.py" \
  --repo-root "$CREPO" --git-commit "$GIT_COMMIT" --git-dirty "$GIT_DIRTY" "$@"
