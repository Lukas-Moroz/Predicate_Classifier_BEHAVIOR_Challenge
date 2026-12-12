#!/usr/bin/env bash
# Stage 0 / WS1 + WS3: extract every source excerpt cited in ORACLE_SWITCH_AUDIT.md and STAGE0_DATA_AVAILABILITY.md
# from pinned git objects (no checkout, no network, no simulator). Writes ../evidence/ws1_source_excerpts.txt and
# ../evidence/ws1_blob_ids.txt. Refuses to overwrite unless FORCE=1.
set -eu
cd "$(dirname "$0")/../../../.."          # repo root (BEHAVIOR-1K-lukas-testing)
EV=predicate_classifier/research_gap_audit/stage0/evidence
OUT=$EV/ws1_source_excerpts.txt; IDS=$EV/ws1_blob_ids.txt
[[ -e $OUT && "${FORCE:-0}" != 1 ]] && { echo "refusing to overwrite $OUT"; exit 1; }
SEQ=f93a3459e567b681eca90ab22337807a42af37f0     # origin/challenge/pi05-baseline tip (merge of PR #48), 2026-10-16
P47=c901766885f89fb45953addb52d473617fedc7b4     # origin/feat/47-phase-detector tip, 2026-10-16
PDD=f15b93a9e3b5769845332f8e8203c29bcedfe53e     # origin/feat/phase-done-detector tip, 2026-10-16
LOCAL=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-dagger-testing/challenge_experiments/quest_teleop
ex() { # commit path first last
  echo "=================== $1:$2 lines $3-$4"; git show "$1:$2" | sed -n "$3,$4p" | nl -ba -v "$3"; }
{
echo "# generated $(date -u +%FT%TZ) by $(basename "$0")"
echo "## local HG-DAgger snapshot (no .git): oldest AutoPhaseOracle, identical to commit 61d2a1adb's rule"
nl -ba "$LOCAL/auto_phase_oracle.py" | sed -n '44,62p;149,165p'
ex $SEQ challenge_experiments/quest_teleop/auto_phase_oracle.py 81 150
ex $SEQ challenge_experiments/quest_teleop/auto_phase_oracle.py 152 225
ex $SEQ challenge_experiments/quest_teleop/auto_phase_oracle.py 263 279
ex $SEQ challenge_experiments/quest_teleop/phase_checker.py 1 47
ex $SEQ challenge_experiments/quest_teleop/phase_checker.py 212 267
ex $SEQ challenge_experiments/quest_teleop/phase_oracle.py 97 107
ex $SEQ OmniGibson/omnigibson/eval/eval.py 87 92
ex $SEQ OmniGibson/omnigibson/eval/eval.py 219 225
ex $SEQ OmniGibson/omnigibson/eval/eval.py 978 991
ex $SEQ OmniGibson/omnigibson/eval/eval.py 1154 1186
ex $SEQ OmniGibson/omnigibson/eval/eval.py 1203 1215
ex $SEQ OmniGibson/omnigibson/eval/eval.py 1284 1303
ex $P47 challenge_experiments/astra_phase/skill_detectors.py 1 27
ex $P47 challenge_experiments/astra_phase/skill_detectors.py 163 172
ex $P47 challenge_experiments/astra_phase/skill_detectors.py 338 363
ex $P47 challenge_experiments/astra_phase/skill_detectors.py 371 416
ex $P47 challenge_experiments/astra_phase/skill_detectors.py 506 513
ex $P47 challenge_experiments/astra_phase/skill_detector_omnigibson.py 1 21
ex $P47 challenge_experiments/astra_phase/skill_detector_omnigibson.py 112 125
ex $P47 challenge_experiments/astra_phase/skill_detector_omnigibson.py 171 176
ex $P47 challenge_experiments/phase_detector_47/WRITEUP.md 5 5
ex $P47 challenge_experiments/phase_detector_47/WRITEUP.md 55 63
ex $P47 challenge_experiments/phase_detector_47/experiments/06-rollout-pace-at-2x.md 34 37
ex $P47 challenge_experiments/phase_detector_47/experiments/06-rollout-pace-at-2x.md 51 63
ex $P47 challenge_experiments/phase_detector_47/experiments/29-closed-loop-ab.md 37 47
ex $P47 challenge_experiments/phase_detector_47/experiments/29-closed-loop-ab.md 70 73
ex $P47 challenge_experiments/phase_detector_47/experiments/29-closed-loop-ab.md 84 91
ex $P47 challenge_experiments/phase_detector_47/results/rollout_pace.json 1 20
ex $P47 challenge_experiments/phase_detector_47/notes/working-log.md 27 28
ex $P47 challenge_experiments/BEHAVIOR_2026_NOTES.md 2163 2170
ex $P47 challenge_experiments/BEHAVIOR_2026_NOTES.md 2199 2205
ex $P47 challenge_experiments/BEHAVIOR_2026_NOTES.md 2257 2268
ex $P47 challenge_experiments/astra_phase/README.md 690 697
ex $PDD challenge_experiments/phase_done/README.md 8 18
ex $PDD challenge_experiments/phase_done/README.md 34 34
ex $PDD challenge_experiments/phase_done/README.md 51 54
ex $PDD challenge_experiments/phase_done/README.md 105 116
ex $PDD challenge_experiments/phase_done/results/SUMMARY.txt 46 50
echo "=================== survey note (machine-readable record of the GCS listing), fleet/e2e/follower item"
git show $P47:challenge_experiments/phase_detector_47/notes/2026-10-16-gcs-rollout-data-survey.json | python3 -c '
import json,sys; d=json.load(sys.stdin); i=d["result"][0]["result"]["items"][0]
print(i["prefix"]); print(i["what"]); print(i["format"])'
echo "=================== absence checks (all remote branches)"
for pat in detector_sequence vm_e2e e2e_resume; do
  n=$(for b in $(git branch -r | grep -v HEAD); do git grep -l "$pat" "$b" -- . 2>/dev/null; done | { grep -v gcs-rollout-data-survey || true; } | wc -l)
  echo "pattern '$pat': files outside the survey note = $n"
done
echo "gcloud on PATH: $(command -v gcloud || echo none); gsutil: $(command -v gsutil || echo none)"
} > "$OUT"
{
for spec in $SEQ:challenge_experiments/quest_teleop/auto_phase_oracle.py $SEQ:challenge_experiments/quest_teleop/phase_checker.py \
            $SEQ:OmniGibson/omnigibson/eval/eval.py $P47:challenge_experiments/astra_phase/skill_detectors.py \
            $P47:challenge_experiments/astra_phase/skill_detector_omnigibson.py $P47:challenge_experiments/phase_detector_47/WRITEUP.md \
            $P47:challenge_experiments/phase_detector_47/results/rollout_pace.json $PDD:challenge_experiments/phase_done/README.md \
            $PDD:challenge_experiments/phase_done/results/SUMMARY.txt $PDD:challenge_experiments/phase_done/new50_phase_plans.json; do
  echo "$(git rev-parse "$spec")  $spec"; done
sha256sum "$LOCAL/auto_phase_oracle.py" "$LOCAL/phase_oracle.py"
} > "$IDS"
echo "wrote $OUT ($(wc -l < "$OUT") lines) and $IDS"
