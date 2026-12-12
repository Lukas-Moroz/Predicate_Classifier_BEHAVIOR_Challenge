#!/usr/bin/env bash
# Reproduce the static evidence for the predicate implementation audit inside the BEHAVIOR Apptainer image.
# CPU only. Does not import omnigibson, launch Isaac Sim, request a GPU, decrypt assets, or generate rollouts.
#
# Usage:
#   predicate_classifier/predicate_implementation_audit/scripts/run_audit.sh
#
# Override with REPO=... SIF=... OGDATA=... if needed. Writes to ../evidence/.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${REPO:-$(cd "$HERE/../../.." && pwd)}"
SIF="${SIF:-/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif}"
OGDATA="${OGDATA:-/mnt/lustre/koa/scratch/lmoroz/og/data}"
CREPO=/workspace/BEHAVIOR-1K
CDATA=/workspace/ogdata
REL=predicate_classifier/predicate_implementation_audit
OUT="$REPO/$REL/evidence"
mkdir -p "$OUT"

GIT_COMMIT="$(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo unknown)"

# 1) Goal-object audit (bddl from the repo checkout; identical to the image's bddl3 except data_generation/sanity_check.py).
apptainer exec \
  --bind "$REPO:$CREPO" --bind "$OGDATA:$CDATA:ro" \
  --env PYTHONPATH="$CREPO/bddl3" --env PYTHONNOUSERSITE=1 \
  "$SIF" \
  /opt/conda/envs/behavior/bin/python "$CREPO/$REL/scripts/audit_goal_objects.py" \
  --repo-root "$CREPO" \
  --instances-root "$CDATA/2026-challenge-task-instances" \
  --assets-root "$CDATA/behavior-1k-assets" \
  --out-dir "$CREPO/$REL/evidence" \
  --git-commit "$GIT_COMMIT"

# 2) Hash every source file cited in source_references.md, in both code trees, so line numbers can be re-checked.
FILES=(
  OmniGibson/omnigibson/object_states/inside.py
  OmniGibson/omnigibson/object_states/on_top.py
  OmniGibson/omnigibson/object_states/next_to.py
  OmniGibson/omnigibson/object_states/open_state.py
  OmniGibson/omnigibson/object_states/adjacency.py
  OmniGibson/omnigibson/object_states/touching.py
  OmniGibson/omnigibson/object_states/aabb.py
  OmniGibson/omnigibson/object_states/contains.py
  OmniGibson/omnigibson/object_states/kinematics_mixin.py
  OmniGibson/omnigibson/object_states/object_state_base.py
  OmniGibson/omnigibson/object_states/factory.py
  OmniGibson/omnigibson/object_states/robot_related_states.py
  OmniGibson/omnigibson/object_states/tensorized_state.py
  OmniGibson/omnigibson/object_states/tensorized_relative_state.py
  OmniGibson/omnigibson/object_states/tensorized_absolute_state.py
  OmniGibson/omnigibson/utils/bddl_utils.py
  OmniGibson/omnigibson/utils/usd_utils.py
  OmniGibson/omnigibson/utils/object_state_utils.py
  OmniGibson/omnigibson/prims/geom_prim.py
  OmniGibson/omnigibson/prims/entity_prim.py
  OmniGibson/omnigibson/prims/rigid_prim.py
  OmniGibson/omnigibson/tasks/behavior_task.py
  OmniGibson/omnigibson/termination_conditions/predicate_goal.py
  OmniGibson/omnigibson/envs/data_wrapper.py
  OmniGibson/omnigibson/envs/hdf5_data_wrapper.py
  OmniGibson/omnigibson/sensors/vision_sensor.py
  OmniGibson/scripts/learning/replay_obs.py
  OmniGibson/setup.py
  bddl3/bddl/predicates.py
  bddl3/bddl/activity.py
  bddl3/bddl/condition_evaluation.py
  bddl3/bddl/knowledge_base/models.py
  bddl3/bddl/bddl_verification.py
)
{
  echo "# sha256 of cited source files. 'repo' = $REPO @ $GIT_COMMIT ; 'image' = /behavior-src inside $SIF"
  echo "# A missing file prints MISSING."
  for f in "${FILES[@]}"; do
    if [ -f "$REPO/$f" ]; then echo "repo  $(sha256sum "$REPO/$f" | cut -d' ' -f1)  $f"; else echo "repo  MISSING  $f"; fi
  done
  apptainer exec "$SIF" bash -c '
    for f in "$@"; do
      if [ -f "/behavior-src/$f" ]; then echo "image $(sha256sum "/behavior-src/$f" | cut -d" " -f1)  $f"; else echo "image MISSING  $f"; fi
    done' _ "${FILES[@]}"
} > "$OUT/source_snapshot_sha256.txt"
echo "wrote $OUT/source_snapshot_sha256.txt"
