#!/bin/bash
# Automated end-of-job review with headless Claude Code.
#   review.sh ROUND RUN_DIR PIPELINE_RC MODE [--dry-run]
# --dry-run: read-only test (cwd = review dir, no Edit, no rerun). Used to test the reviewer on the CPU dev node.
# Auth: if ~/.config/verifier_chain/auth.env (chmod 600) exports ANTHROPIC_API_KEY, the reviewer runs with --bare.
#       Otherwise it uses your normal Claude Code login, isolated from plugins/MCP/skills by flags.
set -uo pipefail
CHAIN_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/chain
V2_DIR=$(dirname "$CHAIN_DIR"); MODEL_DIR=$V2_DIR/model
ROUND=${1:?round}; RUN_DIR=${2:?run_dir}; RC=${3:?rc}; MODE=${4:?mode}; DRY=${5:-}
MAX_ROUNDS=${MAX_ROUNDS:-3}
REVIEW_DIR=$RUN_DIR/review
mkdir -p "$REVIEW_DIR/pre_code" "$REVIEW_DIR/post_code" "$REVIEW_DIR/home"
export CHAIN_DIR V2_DIR MODEL_DIR RUN_DIR REVIEW_DIR
# ~/.local/bin/claude is an absolute symlink into /root/... (valid only inside the Open OnDemand desktop container);
# on compute nodes it is broken (round 1, job 15683654). Resolve it, else use the newest installed version binary.
if [[ -z ${CLAUDE_BIN:-} ]]; then
    CLAUDE_BIN=$(readlink -f "$HOME/.local/bin/claude" 2>/dev/null || true)
    [[ -x "$CLAUDE_BIN" ]] || CLAUDE_BIN=$(ls -d "$HOME"/.local/share/claude/versions/* 2>/dev/null | sort -V | tail -1)
fi
if command -v python3 >/dev/null 2>&1; then PY=(python3); else
    source "$V2_DIR/encoder/env.sh" >/dev/null
    PY=(apptainer exec --cleanenv --bind /mnt/lustre/koa/scratch/lmoroz "$ENCODER_SIF" "$ENCODER_PYTHON"); fi
log() { echo "[$(date '+%F %T')] review r$ROUND: $*"; }

[[ -x "$CLAUDE_BIN" ]] || { log "claude binary not found at $CLAUDE_BIN"; exit 3; }
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 https://api.anthropic.com/ || true)
log "api.anthropic.com reachability: HTTP ${code:-none}"
[[ -n "$code" && "$code" != 000 ]] || { log "no network to the Claude API from $(hostname); skipping review"; exit 4; }

cp "$MODEL_DIR"/*.py "$MODEL_DIR"/config.json "$REVIEW_DIR/pre_code/" 2>/dev/null || true
PREV=$( [[ -s "$CHAIN_DIR/STATUS.md" ]] && tail -5 "$CHAIN_DIR/STATUS.md" | tr '\n' ' ' || echo "none (first round)")
DRY_NOTE=""
[[ $DRY == --dry-run ]] && DRY_NOTE="DRY RUN (test of the reviewer itself): do NOT edit any code; only write REVIEW.md and VERDICT.json in the review directory. Report what you WOULD change."
PROMPT=$("${PY[@]}" "$CHAIN_DIR/chain_state.py" render "$CHAIN_DIR/REVIEW_PROMPT.md" \
    "ROUND=$ROUND" "MAX_ROUNDS=$MAX_ROUNDS" "MODE=$MODE" "RC=$RC" "RUN_DIR=$RUN_DIR" "REVIEW_DIR=$REVIEW_DIR" \
    "MODEL_DIR=$MODEL_DIR" "V2_DIR=$V2_DIR" "CHAIN_DIR=$CHAIN_DIR" "PREV=$PREV" "DRY_RUN_NOTE=$DRY_NOTE")

AUTH_ENV=$HOME/.config/verifier_chain/auth.env
if [[ -r $AUTH_ENV ]]; then
    perm=$(stat -c %a "$AUTH_ENV"); [[ $perm == 600 || $perm == 400 ]] || { log "$AUTH_ENV must be chmod 600"; exit 5; }
    # shellcheck disable=SC1090
    source "$AUTH_ENV"
fi
if [[ -n ${ANTHROPIC_API_KEY:-} ]]; then ISO=(--bare); log "auth: API key (--bare)"
else ISO=(--setting-sources project --strict-mcp-config --disable-slash-commands); log "auth: Claude Code login (isolated)"; fi

ALLOW=(Read Grep Glob Write "Bash(ls:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(wc:*)" "Bash(diff:*)"
       "Bash(grep:*)" "Bash(nvidia-smi:*)" "Bash(bash $CHAIN_DIR/py.sh:*)")
DENY=("Bash(sbatch:*)" "Bash(scancel:*)" "Bash(srun:*)" "Bash(rm:*)" "Bash(mv:*)" "Bash(git:*)" "Bash(curl:*)"
      "Bash(wget:*)" "Bash(ssh:*)" WebFetch WebSearch Agent Task)
if [[ $DRY == --dry-run ]]; then CWD=$REVIEW_DIR; DENY+=(Edit)
else CWD=$MODEL_DIR; ALLOW+=(Edit "Bash(bash $CHAIN_DIR/rerun_train.sh:*)"); fi

log "starting claude (cwd=$CWD, timeout ${REVIEW_TIMEOUT:-45m}, model ${REVIEW_MODEL:-opus})"
cd "$CWD" || exit 6
timeout --kill-after=60 "${REVIEW_TIMEOUT:-45m}" "$CLAUDE_BIN" -p "$PROMPT" "${ISO[@]}" \
    --append-system-prompt-file "$CHAIN_DIR/DECISION_RULES.md" \
    --permission-mode acceptEdits --model "${REVIEW_MODEL:-opus}" --effort "${REVIEW_EFFORT:-high}" \
    --output-format json --no-session-persistence \
    --allowedTools "${ALLOW[@]}" --disallowedTools "${DENY[@]}" \
    > "$REVIEW_DIR/claude_output.json" 2> "$REVIEW_DIR/claude_stderr.log"
crc=$?
log "claude exit code $crc"
cp "$MODEL_DIR"/*.py "$MODEL_DIR"/config.json "$REVIEW_DIR/post_code/" 2>/dev/null || true
diff -ru "$REVIEW_DIR/pre_code" "$REVIEW_DIR/post_code" > "$REVIEW_DIR/code.diff"
log "code changes by reviewer: $(grep -c '^[+-][^+-]' "$REVIEW_DIR/code.diff") changed lines (review/code.diff)"
exit $crc
