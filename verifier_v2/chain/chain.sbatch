#!/bin/bash
# One round of the verifier_v2 chain: run the pipeline on GPU, then a headless Claude review.
#   Submitted by submit_chain.sh as rounds 1..3 with --dependency=afterany on the previous round.
#   Round 1 runs MODE=all (extract + train + evaluate). Later rounds run what the previous review asked for
#   (state/next_round_N.json, default: train on cached features), or exit within seconds if the previous verdict
#   was not REVISE.
# Time: extract ~0.5-1 h + train/eval < 20 min + review <= 45 min, plus margin -> 4 h.
#SBATCH --job-name=verifier-v2-chain
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/chain/logs/chain-%j.log
set -uo pipefail
# Desktop-container leftovers break `apptainer --nv` ("/libs/fakeroot already exists"), per og/HANDOFF.md.
unset APPTAINER_BIND SINGULARITY_BIND
CHAIN_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/chain
V2_DIR=$(dirname "$CHAIN_DIR"); MODEL_DIR=$V2_DIR/model; STATE=$CHAIN_DIR/state
ROUND=${1:?usage: chain.sbatch ROUND}; export MAX_ROUNDS=${MAX_ROUNDS:-3}
JOB=${SLURM_JOB_ID:?submit with sbatch}; RESTART=${SLURM_RESTART_COUNT:-0}
mkdir -p "$STATE" "$CHAIN_DIR/logs"
log() { echo "[$(date '+%F %T')] chain r$ROUND job $JOB: $*"; }
if command -v python3 >/dev/null 2>&1; then PY=(python3); else
    source "$V2_DIR/encoder/env.sh" >/dev/null
    PY=(apptainer exec --cleanenv --bind /mnt/lustre/koa/scratch/lmoroz "$ENCODER_SIF" "$ENCODER_PYTHON"); fi
CS() { "${PY[@]}" "$CHAIN_DIR/chain_state.py" "$@"; }

# 0. already finalized (e.g. after a requeue)?
[[ -s "$STATE/round_$ROUND.json" ]] && { log "round already finalized; exiting"; exit 0; }

# 1. gate on the previous round
if (( ROUND > 1 )); then
    prev=$(CS prev-verdict "$STATE" "$ROUND")
    if [[ $prev != REVISE ]]; then CS skip "$STATE" "$ROUND" "previous verdict $prev" "$JOB"; log "skipped (previous: $prev)"; exit 0; fi
fi

# 2. what to run
if (( ROUND == 1 )); then MODE=${ROUND1_MODE:-all}
else eval "$(CS next-env "$STATE" "$ROUND")"; fi
export SAMPLES=${CHAIN_SAMPLES:-$V2_DIR/train_sets/open_hard/samples.parquet} DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
export RUN_DIR=$MODEL_DIR/runs/chain_r${ROUND}_${JOB}$([[ $RESTART -gt 0 ]] && echo "_restart$RESTART")
log "MODE=$MODE RUN_DIR=$RUN_DIR host=$(hostname) restart=$RESTART"

# 3. pipeline (failures are reviewed, not fatal)
bash "$MODEL_DIR/run_pipeline.sh" "$MODE"; rc=$?
log "pipeline exit code $rc"
mkdir -p "$RUN_DIR"

# 4. review
bash "$CHAIN_DIR/review.sh" "$ROUND" "$RUN_DIR" "$rc" "$MODE"; rrc=$?
log "review exit code $rrc"

# 5. record the verdict (missing/invalid VERDICT.json -> NO_REVIEW -> later rounds skip)
verdict=$(CS finalize "$STATE" "$ROUND" "$MAX_ROUNDS" "$JOB" "$RUN_DIR" "$RUN_DIR/review" "$rc" "$MODE")
log "verdict: $verdict  (see $RUN_DIR/review/REVIEW.md and $CHAIN_DIR/STATUS.md)"
exit 0
