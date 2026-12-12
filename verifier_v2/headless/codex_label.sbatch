#!/bin/bash
# Overnight headless Codex job: continue the inside/ontop labeling in verifier_v2/data_relational/.
# Submit from a KOA login shell AFTER closing the interactive Codex session (two Codex agents must not edit
# data_relational/ at the same time):
#   sbatch codex_label.sbatch
#
# SANDBOX (your decision): CODEX_SANDBOX=workspace-write (default) | danger-full-access
#   - workspace-write: Codex can write only inside data_relational/ (+ this run dir). On the KOA Open OnDemand
#     container its bubblewrap sandbox FAILED ("bwrap: Can't bind mount /oldroot/"), so every command failed. Whether it
#     works on a bare batch node is untested. If this job's log says SANDBOX_BROKEN, decide whether to resubmit with:
#       sbatch --export=ALL,CODEX_SANDBOX=danger-full-access codex_label.sbatch
#   - danger-full-access: no sandbox. Codex can run anything your account can (read/write all your files, network).
#     Only the prompt below limits it. Your interactive VS Code Codex may already run like this (unverified).
#SBATCH --job-name=codex-relational-labels
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=48G
#SBATCH --time=12:00:00
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/headless/logs/codex-%j.log
set -uo pipefail
V2=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
REL=$V2/data_relational; JOB=${SLURM_JOB_ID:?submit with sbatch}
OUT=$V2/headless/runs/codex_$JOB; mkdir -p "$OUT" "$V2/headless/logs"
CODEX_BIN=${CODEX_BIN:-$(ls -d "$HOME"/.vscode-server/extensions/openai.chatgpt-*/bin/linux-x86_64/codex 2>/dev/null | tail -1)}
MODE=${CODEX_SANDBOX:-workspace-write}
log() { echo "[$(date '+%F %T')] codex-label $JOB: $*"; }
[[ -x "$CODEX_BIN" ]] || { log "codex binary not found"; exit 3; }
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
log "codex=$CODEX_BIN sandbox=$MODE host=$(hostname)"

PROMPT="You are running unattended overnight as a Slurm batch job on a KOA CPU node (12 CPUs, 48 GB, 12 h, no GPU).
No human will answer questions; make conservative decisions and document them.
Continue the work in $REL described in $V2/HANDOFF_RELATIONAL_LABELS.md. Read that first, then $REL/FEASIBILITY.md and
whatever already exists in $REL (your earlier interactive session built inside_build_v1/v2, verify_samples.py,
replay_relations.py/.sbatch). Do not redo finished work.
Priorities, in order:
1. INSIDE labels at scale, offline on CPU with the validated reconstruction: finish task 67, then add more tasks
   whose BDDL goals contain inside (prefer tasks whose recordings are already in $V2/data/raw, then download
   ~6-8 episodes per new task from Hugging Face at pinned revisions; keep total new downloads < 150 GB). Aim for
   >= 6 tasks across >= 2 scenes and >= 3 container categories, with one whole task held out (test_heldout_task).
   Mark near-boundary rows (calibrated band), invisible cases (object in a closed container) and anything
   unresolved as label -1 or flagged. Never guess.
2. Write $REL/samples.parquet + $REL/samples_extra.parquet in EXACTLY the schema of $V2/README.md (same as
   $V2/data/samples.parquet), validate with verify_samples.py, and produce contact sheets for visual QC.
3. ONTOP: prepare (do not submit) the contact-enabled GPU replay job and CPU-test what you can.
4. Write $REL/OVERNIGHT_REPORT.md: tasks, counts per split x label, what is verified vs assumed, problems, exact
   rebuild commands, and what the user must submit by hand.
Hard rules: write only inside $REL and $OUT. Never modify $V2/data, $V2/model, $V2/encoder, $V2/chain, other
project folders, or git. Never delete data you did not create. Never submit or cancel Slurm jobs. Checkpoint progress
to disk often (the job may hit its time limit)."

SBX=(--sandbox "$MODE")
[[ $MODE == workspace-write ]] && SBX+=(-c sandbox_workspace_write.network_access=true --add-dir "$OUT")
"$CODEX_BIN" exec --skip-git-repo-check "${SBX[@]}" -c approval_policy=never -C "$REL" \
    -o "$OUT/last_message.md" --json "$PROMPT" > "$OUT/codex_events.jsonl" 2> "$OUT/codex_stderr.log"
rc=$?
log "codex exit $rc"
if grep -q "bwrap: Can't" "$OUT/codex_events.jsonl" "$OUT/codex_stderr.log" 2>/dev/null; then
    log "SANDBOX_BROKEN: Codex's bubblewrap sandbox cannot start on this node; see the header of this script."
fi
log "report: $REL/OVERNIGHT_REPORT.md ; last message: $OUT/last_message.md"
