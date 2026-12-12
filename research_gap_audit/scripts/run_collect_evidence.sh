#!/usr/bin/env bash
# Read-only evidence for research_gap_audit: hashes + cited line excerpts from the HG-DAgger snapshot
# (BEHAVIOR-1K-lukas-dagger-testing, notes end 2026-09-28) and the openpi-comet-b1k policy code.
# No simulator, no GPU, no writes outside this audit's evidence/ directory.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$HERE/evidence"; mkdir -p "$OUT"
L=/mnt/lustre/koa/scratch/lmoroz
D=$L/BEHAVIOR-1K-lukas-dagger-testing
P=$L/openpi-comet-b1k
R=$L/BEHAVIOR-1K-lukas-testing
Q=$D/challenge_experiments/quest_teleop

{
  echo "# generated $(date -u +%FT%TZ); dagger tree is not a git repo (snapshot); openpi HEAD $(git -C $P rev-parse --short HEAD 2>/dev/null || echo NA)"
  sha256sum $D/OmniGibson/omnigibson/eval/eval.py $D/OmniGibson/omnigibson/eval/evaluator.py \
    $Q/rewind.py $Q/auto_phase_oracle.py $Q/intervention.py $Q/phase_oracle.py \
    $D/challenge_experiments/BEHAVIOR_2026_NOTES.md $D/challenge_experiments/expand_sg_state_to_256.py \
    $P/src/openpi/policies/b1k_policy.py $P/src/openpi/shared/eval_b1k_wrapper.py \
    $R/OmniGibson/omnigibson/eval/utils/eval_utils.py $R/OmniGibson/omnigibson/robots/robot.py
  echo "## og/src evaluator.py (pi0.5 runs) vs dagger evaluator.py"
  sha256sum $L/og/src/OmniGibson/omnigibson/eval/evaluator.py
} > "$OUT/source_sha256.txt"

{
  ex() { echo "=== $1:$2-$3"; sed -n "$2,$3p" "$1" | nl -ba -v "$2"; }
  ex $D/OmniGibson/omnigibson/eval/eval.py 102 118      # --intervene modes incl. auto_phase oracle
  ex $D/OmniGibson/omnigibson/eval/eval.py 151 175      # recover mode / harvest folders / mark lead
  ex $D/OmniGibson/omnigibson/eval/eval.py 184 190      # --resume_regrasp / --resume_labels
  ex $D/OmniGibson/omnigibson/eval/eval.py 255 277      # resume step from q-stall or failure_mark.json
  ex $D/OmniGibson/omnigibson/eval/eval.py 728 765      # policy wrapper chain (FixedPhase / PhaseOracle / AutoPhaseOracle)
  ex $D/OmniGibson/omnigibson/eval/eval.py 644 648      # seed_everything
  ex $D/OmniGibson/omnigibson/eval/evaluator.py 262 272 # step(): policy.forward -> env.step; last_policy_info subtask trace
  ex $Q/auto_phase_oracle.py 1 25
  ex $Q/auto_phase_oracle.py 30 62
  ex $Q/auto_phase_oracle.py 145 165
  ex $Q/rewind.py 88 150                               # regrasp incl. 12 cm fallback
  ex $Q/rewind.py 152 182                              # restore
  ex $Q/intervention.py 44 49                          # swap_arms_to_ik
  ex $Q/intervention.py 278 316                        # gate forward: replaces action
  ex $Q/intervention.py 359 402                        # AG guard on controller swap; base.reset()
  ex $Q/phase_oracle.py 98 106
  ex $D/challenge_experiments/BEHAVIOR_2026_NOTES.md 114 147    # pt50 failure patterns
  ex $D/challenge_experiments/BEHAVIOR_2026_NOTES.md 1900 1904  # rule oracle result
  ex $D/challenge_experiments/BEHAVIOR_2026_NOTES.md 1924 1927  # replayed demo states lack AG; regrasp
  ex $D/challenge_experiments/BEHAVIOR_2026_NOTES.md 2008 2014  # phase-boundary hold => follower stops, planner advances
  ex $P/src/openpi/policies/b1k_policy.py 34 60        # model state: gripper width = sum of finger qpos
  ex $P/src/openpi/shared/eval_b1k_wrapper.py 94 100   # reset() drops action queue
  ex $P/src/openpi/shared/eval_b1k_wrapper.py 264 313  # receding horizon; gripper not binarized
  ex $R/OmniGibson/omnigibson/eval/utils/eval_utils.py 101 135  # 23-D action + 61-D proprio indices
} > "$OUT/cited_source_lines.txt"

# 2025 (256-D) proprio layout used by openpi-comet's extract_state_from_proprio
git -C $R show v3.7.2:OmniGibson/omnigibson/learning/utils/eval_utils.py | sed -n 76,124p | nl -ba -v 76 \
  > "$OUT/proprio_256_layout_v3.7.2.txt"

# Absence check: the planner / end-of-phase detector / scripted recoverers described in the HG-DAgger preprint
{
  echo "## grep for planner / end-of-phase / recoverer code in local trees (expect none beyond the oracles)"
  grep -rlI -i "recoverer\|end_of_phase\|end-of-phase\|PhasePlanner\|phase_planner" \
    $D/challenge_experiments $D/OmniGibson/omnigibson/eval $P/scripts $P/src 2>/dev/null || echo "(no matches)"
  echo "## last dated section of the notes"
  grep -o '^##.*2026-[0-9-]*' $D/challenge_experiments/BEHAVIOR_2026_NOTES.md | tail -1
} > "$OUT/absence_check.txt"
echo "evidence written to $OUT"
