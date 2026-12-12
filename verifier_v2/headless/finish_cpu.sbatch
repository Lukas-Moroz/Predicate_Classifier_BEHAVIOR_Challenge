#!/bin/bash
# Headless CPU job that finishes the verifier_v2 CPU prep without a live session.
#   1. runs model/cpu_verify.sh (deterministic; result exists even if step 2 fails)
#   2. runs a headless Claude "finisher" (claude -p) that reads RESUME.md + the verify log, fixes model/ code if
#      needed, re-verifies, completes model/SUBMIT.md, and writes headless/runs/<job>/FINISH_REPORT.md + STATUS.json
#   3. OPTIONAL (off by default): if AUTO_SUBMIT_CHAIN=1 and the finisher declares READY, submits the GPU chain.
# Submit from a KOA login shell:
#   sbatch finish_cpu.sbatch                                   # prep only
#   sbatch --export=ALL,AUTO_SUBMIT_CHAIN=1 finish_cpu.sbatch  # prep, then queue the 3 GPU rounds if READY
# Partition: CPU partition `shared` assumed; change if KOA uses another name (sinfo -s).
#SBATCH --job-name=verifier-v2-finish
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=32G
#SBATCH --time=08:00:00
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/headless/logs/finish-%j.log
set -uo pipefail
V2=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
H=$V2/headless; MODEL_DIR=$V2/model; CHAIN_DIR=$V2/chain
JOB=${SLURM_JOB_ID:?submit with sbatch}
OUT=$H/runs/$JOB; mkdir -p "$OUT/home" "$H/logs"
log() { echo "[$(date '+%F %T')] finish $JOB: $*"; }
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest

# 1. deterministic CPU verification
log "step 1: cpu_verify.sh"
( cd "$MODEL_DIR" && bash cpu_verify.sh ) > "$OUT/cpu_verify.log" 2>&1; vrc=$?
log "cpu_verify exit $vrc; last line: $(tail -1 "$OUT/cpu_verify.log")"

# 2. headless finisher
# ~/.local/bin/claude is an absolute symlink into /root/... (valid only inside the Open OnDemand desktop container);
# on compute nodes it is broken (round 1, job 15683654). Resolve it, else use the newest installed version binary.
if [[ -z ${CLAUDE_BIN:-} ]]; then
    CLAUDE_BIN=$(readlink -f "$HOME/.local/bin/claude" 2>/dev/null || true)
    [[ -x "$CLAUDE_BIN" ]] || CLAUDE_BIN=$(ls -d "$HOME"/.local/share/claude/versions/* 2>/dev/null | sort -V | tail -1)
fi
AUTH_ENV=$HOME/.config/verifier_chain/auth.env
[[ -r $AUTH_ENV && $(stat -c %a "$AUTH_ENV") =~ ^[46]00$ ]] && source "$AUTH_ENV"
if [[ -n ${ANTHROPIC_API_KEY:-} ]]; then ISO=(--bare); else ISO=(--setting-sources project --strict-mcp-config --disable-slash-commands); fi
export REVIEW_DIR=$OUT   # lets chain/py.sh run analysis scripts written into $OUT
PROMPT="You are a headless finisher for the verifier_v2 project. No human is watching; work carefully and conservatively.
Read: $V2/RESUME.md, $V2/README.md, $V2/../RESEARCH_ANCHOR_V2.md, $MODEL_DIR/SUBMIT.md, and the CPU verification log
$OUT/cpu_verify.log (exit code $vrc). Goal: leave model/ in a state where the GPU chain ($CHAIN_DIR/README.md) can be
submitted with confidence.
1. If cpu_verify failed or is incomplete, find the cause and fix it with minimal edits in $MODEL_DIR (only *.py,
   *.sh except train.sbatch's SBATCH header, config.json, SUBMIT.md). Re-run: bash $MODEL_DIR/cpu_verify.sh
   (takes 30-60 min on CPU; you may run it at most 2 more times).
2. Check that evaluate.py reports these slices for all methods and baselines: all labeled; flags==''; role=='target';
   held-out same-model (test_heldout_task rows with args in top_cabinet_lkxmne_0/1/2); crop_clipped; per category
   and per task. Check the training filter: label != -1 and no 'near_occluder' flag. Add anything missing, then
   re-verify.
3. Keep the interface used by $CHAIN_DIR/chain.sbatch stable: run_pipeline.sh MODE with RUN_DIR/SAMPLES/DEVICE/
   SUBSET/FEATURE_DIR env.
4. Never modify $V2/data, $V2/encoder, $V2/chain, $V2/data_relational, or anything outside $MODEL_DIR except $OUT.
   Never delete runs or feature dirs; never submit or cancel jobs; no network.
5. Write $OUT/FINISH_REPORT.md: what passed, what you changed (and why), what is verified vs only verifiable on GPU.
   Write $OUT/STATUS.json: {\"status\": \"READY\" or \"NOT_READY\", \"reason\": \"...\"}. READY only if the latest
   cpu_verify run ends with CPU_VERIFY_OK and the eval slices exist."
mkdir -p "$OUT/model_before"; cp "$MODEL_DIR"/*.py "$MODEL_DIR"/*.sh "$MODEL_DIR"/*.sbatch "$MODEL_DIR"/*.json "$MODEL_DIR"/*.md "$OUT/model_before/" 2>/dev/null || true
ALLOW=(Read Grep Glob Edit Write "Bash(ls:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(wc:*)" "Bash(diff:*)"
       "Bash(grep:*)" "Bash(bash $MODEL_DIR/cpu_verify.sh:*)" "Bash(bash $MODEL_DIR/run_pipeline.sh:*)"
       "Bash(bash $CHAIN_DIR/py.sh:*)")
DENY=("Bash(sbatch:*)" "Bash(scancel:*)" "Bash(srun:*)" "Bash(rm:*)" "Bash(git:*)" "Bash(curl:*)" "Bash(wget:*)"
      "Bash(ssh:*)" WebFetch WebSearch)
log "step 2: claude finisher"
cd "$MODEL_DIR"
timeout --kill-after=60 "${FINISH_TIMEOUT:-5h}" "$CLAUDE_BIN" -p "$PROMPT" "${ISO[@]}" --add-dir "$OUT" \
    --permission-mode acceptEdits --model "${FINISH_MODEL:-opus}" --effort high --output-format json \
    --no-session-persistence --allowedTools "${ALLOW[@]}" --disallowedTools "${DENY[@]}" \
    > "$OUT/claude_output.json" 2> "$OUT/claude_stderr.log"
log "claude exit $?"
for f in "$OUT"/model_before/*; do diff -u "$f" "$MODEL_DIR/$(basename "$f")"; done > "$OUT/code.diff" 2>&1

# 3. optional auto-submit of the GPU chain
status=$(python3 -c "import json;print(json.load(open('$OUT/STATUS.json'))['status'])" 2>/dev/null || echo MISSING)
log "finisher status: $status"
if [[ ${AUTO_SUBMIT_CHAIN:-0} == 1 && $status == READY ]]; then
    if command -v sbatch >/dev/null 2>&1; then log "auto-submitting GPU chain"; bash "$CHAIN_DIR/submit_chain.sh" | tee -a "$OUT/chain_submit.log"
    else log "sbatch not available inside this job; submit the chain manually"; fi
fi
log "done. Report: $OUT/FINISH_REPORT.md"
