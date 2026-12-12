#!/bin/bash
# verifier_v2/model/run_pipeline.sh -- smoke -> extract_features -> train -> evaluate, inside the SIF + overlay.
# Called by train.sbatch (DEVICE=cuda) and used verbatim for the CPU verification (DEVICE=cpu, SUBSET>0).
#
# Env inputs (all optional except RUN_DIR):
#   RUN_DIR   output directory (created; must not already exist)
#   SAMPLES   samples parquet (default ../data/samples.parquet)
#   DEVICE    cuda | cpu (default cuda)
#   SUBSET    stratified subset size for extract_features (0 = all rows; default 0)
#   EPOCHS    override epochs in config.json (default: config.json value)
#   BATCH     image batch size for extraction (default 64 on cuda, 8 on cpu)
#   THREADS   torch CPU threads (default ${SLURM_CPUS_PER_TASK:-8})
#   DETERMINISM strict | warn (default strict)
#   BOOTSTRAP episode bootstrap resamples (default 1000)
set -euo pipefail

MODEL_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
REPO=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
: "${RUN_DIR:?set RUN_DIR}"
SAMPLES=$(realpath "${SAMPLES:-$MODEL_DIR/../data/samples.parquet}")
DEVICE=${DEVICE:-cuda}
SUBSET=${SUBSET:-0}
THREADS=${THREADS:-${SLURM_CPUS_PER_TASK:-8}}
DETERMINISM=${DETERMINISM:-strict}
BOOTSTRAP=${BOOTSTRAP:-1000}
if [[ $DEVICE == cuda ]]; then BATCH=${BATCH:-64}; else BATCH=${BATCH:-8}; fi

[[ -r "$SAMPLES" ]] || { echo "samples parquet not found: $SAMPLES" >&2; exit 2; }
[[ ! -e "$RUN_DIR" ]] || { echo "RUN_DIR exists, refusing to overwrite: $RUN_DIR" >&2; exit 2; }
mkdir -p "$RUN_DIR"/{home,tmp,code,logs}
RUN_DIR=$(realpath "$RUN_DIR")

# shellcheck source=../encoder/env.sh
source "$MODEL_DIR/../encoder/env.sh"
encoder_check
if ! command -v apptainer >/dev/null 2>&1; then module load tools/Singularity/latest; fi

ts() { date '+%F %T'; }
echo "[$(ts)] run_pipeline: DEVICE=$DEVICE SAMPLES=$SAMPLES SUBSET=$SUBSET RUN_DIR=$RUN_DIR host=$(hostname)"

# ---- provenance (host side)
cp "$MODEL_DIR"/{common,smoke,extract_features,train,evaluate}.py "$MODEL_DIR"/config.json \
   "$MODEL_DIR"/run_pipeline.sh "$MODEL_DIR"/train.sbatch "$RUN_DIR/code/"
cp "$MODEL_DIR/../encoder/ENCODER.json" "$MODEL_DIR/../encoder/env.sh" "$RUN_DIR/code/"
( cd "$RUN_DIR/code" && sha256sum ./* ) > "$RUN_DIR/code.sha256"
sha256sum "$SAMPLES" > "$RUN_DIR/samples.sha256"
{ git -C "$REPO" rev-parse HEAD; git -C "$REPO" status --porcelain -- predicate_classifier/verifier_v2 | head -50; } \
    > "$RUN_DIR/git_rev.txt" 2>&1 || true
apptainer --version > "$RUN_DIR/apptainer_version.txt" 2>&1 || true
stat -c '%n %s %Y' "$ENCODER_SIF" > "$RUN_DIR/sif_stat.txt"
env | grep -E '^(SLURM_|CUDA_VISIBLE)' | sort > "$RUN_DIR/slurm_env.txt" || true
if [[ $DEVICE == cuda ]]; then
    nvidia-smi > "$RUN_DIR/nvidia-smi.txt" 2>&1
    nvidia-smi --query-gpu=name,uuid,memory.total,driver_version --format=csv >> "$RUN_DIR/nvidia-smi.txt" 2>&1
    # background utilisation log (killed on exit)
    nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,memory.total --format=csv -l 30 \
        > "$RUN_DIR/logs/nvidia-smi-monitor.csv" 2>&1 &
    SMI_PID=$!
    trap 'kill $SMI_PID 2>/dev/null || true' EXIT
fi

# ---- container prefix (encoder env + offline + determinism + writable run dir only)
CARGS=(--home "$RUN_DIR/home"
       --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro"
       --bind "$RUN_DIR:$RUN_DIR:rw"
       "${ENCODER_APPTAINER_ARGS[@]}"
       --env "TMPDIR=$RUN_DIR/tmp" --env "MPLCONFIGDIR=$RUN_DIR/tmp/mpl"
       --env CUBLAS_WORKSPACE_CONFIG=:4096:8 --env PYTHONHASHSEED=0
       --env "OMP_NUM_THREADS=$THREADS" --env "HF_HOME=$RUN_DIR/home/.cache/huggingface"
       --pwd "$MODEL_DIR")
if [[ $DEVICE == cuda ]]; then
    CARGS=(--nv "${CARGS[@]}")
    [[ -n ${CUDA_VISIBLE_DEVICES:-} ]] && CARGS+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES")
fi
run_py() { apptainer exec "${CARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"; }

# ---- versions inside the container
run_py - > "$RUN_DIR/versions.txt" 2>&1 <<'EOF'
import json, os, subprocess, sys
from common import runtime_info
print(json.dumps(runtime_info(), indent=1))
print("HF_HUB_OFFLINE", os.environ.get("HF_HUB_OFFLINE"), "TRANSFORMERS_OFFLINE", os.environ.get("TRANSFORMERS_OFFLINE"),
      "CUBLAS_WORKSPACE_CONFIG", os.environ.get("CUBLAS_WORKSPACE_CONFIG"))
print(subprocess.run([sys.executable, "-m", "pip", "list", "--disable-pip-version-check"], capture_output=True, text=True).stdout)
EOF
echo "[$(ts)] versions recorded"; head -20 "$RUN_DIR/versions.txt"

EP_ARGS=(); [[ -n ${EPOCHS:-} ]] && EP_ARGS=(--epochs "$EPOCHS")

echo "[$(ts)] STAGE 1/4 smoke ($DEVICE)"
run_py smoke.py --samples "$SAMPLES" --out "$RUN_DIR/smoke" --device "$DEVICE" --determinism "$DETERMINISM" \
    2>&1 | tee "$RUN_DIR/logs/smoke.log"
[[ -s "$RUN_DIR/smoke/smoke_passed.json" ]] || { echo "[$(ts)] smoke did not pass -- aborting" >&2; exit 3; }

echo "[$(ts)] STAGE 2/4 extract_features"
run_py extract_features.py --samples "$SAMPLES" --out "$RUN_DIR/features/features.pt" --device "$DEVICE" \
    --batch-size "$BATCH" --num-threads "$THREADS" --subset "$SUBSET" --determinism "$DETERMINISM" \
    2>&1 | tee "$RUN_DIR/logs/extract_features.log"

echo "[$(ts)] STAGE 3/4 train"
run_py train.py --features "$RUN_DIR/features/features.pt" --samples "$SAMPLES" --out "$RUN_DIR/train" \
    --device "$DEVICE" --config config.json --determinism "$DETERMINISM" "${EP_ARGS[@]}" \
    2>&1 | tee "$RUN_DIR/logs/train.log"

echo "[$(ts)] STAGE 4/4 evaluate"
run_py evaluate.py --samples "$SAMPLES" --run "$RUN_DIR/train" --out "$RUN_DIR/eval" --bootstrap "$BOOTSTRAP" \
    2>&1 | tee "$RUN_DIR/logs/evaluate.log"

echo "[$(ts)] DONE -> $RUN_DIR/eval/metrics.md"
