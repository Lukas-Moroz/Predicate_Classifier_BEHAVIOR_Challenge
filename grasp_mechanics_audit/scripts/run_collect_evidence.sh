#!/usr/bin/env bash
# Read-only evidence collection for grasp_mechanics_audit.
# Re-extracts every cited source line and hashes source files so line citations can be re-checked.
# Does NOT launch OmniGibson, does NOT use a GPU, does NOT modify any source.
#   Usage: bash predicate_classifier/grasp_mechanics_audit/scripts/run_collect_evidence.sh
# Optional: set OG=/mnt/lustre/koa/scratch/lmoroz/og to also hash og/src and the image's /behavior-src
# (the image read uses `apptainer exec ... cat`, which reads files and starts no simulator).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
OUT="$REPO/predicate_classifier/grasp_mechanics_audit/evidence"
mkdir -p "$OUT"
cd "$REPO"

R=OmniGibson/omnigibson/robots/robot.py
C=OmniGibson/omnigibson/controllers/multi_finger_gripper_controller.py
U=OmniGibson/omnigibson/utils/usd_utils.py
S=OmniGibson/omnigibson/simulator.py
Q=joylo/gello/utils/qa_utils.py
FILES=($R $C $U $S $Q
  OmniGibson/omnigibson/eval/r1pro.yaml OmniGibson/omnigibson/eval/evaluator.py
  OmniGibson/omnigibson/eval/utils/eval_utils.py OmniGibson/omnigibson/controllers/controller_base.py
  OmniGibson/omnigibson/controllers/ik_controller.py OmniGibson/omnigibson/prims/entity_prim.py
  OmniGibson/omnigibson/tasks/behavior_task.py
  OmniGibson/omnigibson/action_primitives/starter_semantic_action_primitives.py
  joylo/gello/robots/og_robot.py joylo/gello/utils/og_teleop_utils.py joylo/gello/utils/og_teleop_cfg.py)

{
  echo "# generated $(date -u +%FT%TZ)  repo HEAD $(git rev-parse HEAD)"
  for f in "${FILES[@]}"; do sha256sum "$f"; done
} > "$OUT/source_sha256.txt"

{
  echo "# repo HEAD $(git rev-parse HEAD)"
  ex() { echo "=== $1:$2-$3"; sed -n "$2,$3p" "$1" | nl -ba -v "$2"; }
  ex $R 76 85      # macros: mass threshold, GRASP_WINDOW, RELEASE_WINDOW, unused CONSTRAINT_VIOLATION_THRESHOLD
  ex $R 822 897    # post_step + _handle_assisted_grasping
  ex $R 1105 1121  # load_state release path
  ex $R 1296 1330  # per-robot rigid contact view (dynamic bodies only)
  ex $R 1332 1365  # _find_finger_contact_position
  ex $R 1582 1587  # proprio: grasp_{arm}, gripper_{arm}_qpos/qvel
  ex $R 1957 1985  # is_grasping (assisted branch)
  ex $R 2047 2075  # _release_grasp / release_grasp_immediately
  ex $R 2564 2590  # joint type + 10 kg limit
  ex $R 3130 3204  # _calculate_in_hand_object
  ex $R 3270 3286  # _handle_release_window
  ex $R 3431 3451  # default gripper controller config (position, binary default)
  ex $R 3497 3613  # _maybe_establish_grasp / _establish_grasp / _create_assisted_grasp_joint
  ex $U 108 222    # create_joint: break_force/break_torque only set when not None
  ex $S 1418 1440  # post_step called in pre-physics callback (every physics substep)
  ex $C 20 22      # POS_TOLERANCE / VEL_TOLERANCE
  ex $C 210 245    # compute_control (smooth mode passthrough)
  ex $C 253 335    # _update_grasping_state heuristic
  ex $Q 583 660    # FailedGraspMetric
  ex $Q 1227 1237  # failed_grasp metric registered as SOFT
  ex OmniGibson/omnigibson/eval/r1pro.yaml 13 57
  ex OmniGibson/omnigibson/eval/utils/eval_utils.py 101 135
  ex OmniGibson/omnigibson/eval/utils/eval_utils.py 197 203
  ex OmniGibson/omnigibson/eval/evaluator.py 247 264
  ex joylo/gello/robots/og_robot.py 204 207
  ex joylo/gello/robots/og_robot.py 239 256
  ex joylo/gello/robots/og_robot.py 936 944
  ex joylo/gello/utils/og_teleop_utils.py 1359 1364
  ex joylo/gello/utils/og_teleop_utils.py 1570 1576
  ex OmniGibson/omnigibson/controllers/ik_controller.py 504 520
  ex OmniGibson/omnigibson/tasks/behavior_task.py 605 608
} > "$OUT/cited_source_lines.txt"

# Grep-level negative evidence: nothing sets a break force on the AG joint, violation threshold unused.
{
  echo "## grep breakForce / break_force / CONSTRAINT_VIOLATION_THRESHOLD in OmniGibson/omnigibson"
  grep -rn "breakForce\|break_force\|break_torque\|CONSTRAINT_VIOLATION_THRESHOLD" OmniGibson/omnigibson --include=*.py || true
  echo "## external callers of grasp internals"
  grep -rn "_ag_obj_in_hand\|release_grasp_immediately\|_establish_grasp\|is_grasping(" OmniGibson/omnigibson joylo --include=*.py | grep -v "robots/robot.py" || true
} > "$OUT/negative_evidence_grep.txt"

# Version history of the mechanism (affects older demonstrations).
{
  echo "## GRASP_WINDOW value + time unit per commit"
  for c in $(git log --format=%h -G "m.GRASP_WINDOW = " -- OmniGibson/omnigibson/robots/manipulation_robot.py $R); do
    v=$(git show "$c" | grep "^+m.GRASP_WINDOW" | head -1 || true)
    echo "$c $(git log -1 --format='%ad %s' --date=short "$c") | $v"
  done
  echo "## tags"
  for t in v3.7.0 v3.7.2 v3.9.0; do echo "$t $(git log -1 --format=%ad --date=short $t)"; done
  for t in v3.7.0 v3.7.2; do
    echo "## $t manipulation_robot.py"
    git show "$t:OmniGibson/omnigibson/robots/manipulation_robot.py" | grep -n "m.GRASP_WINDOW =\|m.RELEASE_WINDOW =\|time_in_grasp = \|_ag_freeze_gripper\[arm\] = True\|breakForce" || true
  done
  echo "## freeze removal / refactor"
  git log --format='%h %ad %s' --date=short -S "_ag_freeze_gripper" -- $R
  echo "## v3.9.0 contains: $(git tag --contains f5d0017b6 | tr '\n' ' ')"
} > "$OUT/mechanism_history.txt"

if [[ -n "${OG:-}" ]]; then
  {
    for f in $R $C $U $S OmniGibson/omnigibson/eval/r1pro.yaml; do
      a=$(sha256sum "$f" | cut -c1-16)
      b=$(sha256sum "$OG/src/$f" 2>/dev/null | cut -c1-16 || echo NA)
      c=$(apptainer exec "$OG/behavior.sif" cat "/behavior-src/$f" 2>/dev/null | sha256sum | cut -c1-16)
      echo "$f repo=$a og_src=$b image_3.9.3=$c"
    done
    echo "## robot.py diff repo vs image (expect only a _controllers guard at ~986)"
    diff $R <(apptainer exec "$OG/behavior.sif" cat /behavior-src/$R) || true
  } > "$OUT/cross_tree_hashes.txt"
fi
echo "evidence written to $OUT"
