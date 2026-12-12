#!/bin/bash
# experiments/spatial/spatial_pipeline.sh ENCODER DATASET -- smoke -> chunked/resumable spatial extraction.
# Modeled on model/run_pipeline.sh (MODE=extract): same SIF + encoder overlay, offline, frozen code copy, provenance,
# short TMPDIR, nvidia-smi monitor, smoke_with_fallback. Used by spatial.sbatch (GPU) and cpu_verify.sh (CPU).
#
#   ENCODER : base   -> verifier_v2/encoder/ENCODER.json (google/siglip-base-patch16-384 @41aec1c8, as v1/v2)
#             so400m -> experiments/spatial/encoders/so400m/ENCODER.json (google/siglip-so400m-patch14-384 @9fdffc58)
#   DATASET : open_hard | inside_v2 | toggled_v1  (frozen verifier_v2/train_sets/<name>/samples.parquet) or a path
#
# Env (all optional except RUN_DIR):
#   RUN_DIR      per-invocation output dir (created; must not already exist)
#   DEVICE       cuda | cpu (default cuda)
#   SUBSET       stratified subset size (0 = all rows; default 0)
#   EXTRACT_ARGS extra extract_spatial args, e.g. "--stride 2", "--max-per-split N", "--fp16-autocast"
#   BATCH        image batch (default cuda: base 64 / so400m 32; cpu 8); WORKERS decode workers (cuda 6 / cpu 2)
#   THREADS      CPU budget (default ${SLURM_CPUS_PER_TASK:-8}); DETERMINISM strict|warn (default strict)
# Feature dir (stable, shared by all jobs with the same encoder+samples+selection):
#   experiments/spatial/features/<encoder-tag>_<samples-sha16>[selection]/   (DONE.json when complete)
set -euo pipefail

ENCODER=${1:?usage: spatial_pipeline.sh base|so400m DATASET}
DATASET=${2:?usage: spatial_pipeline.sh base|so400m open_hard|inside_v2|toggled_v1|/path/samples.parquet}
SPATIAL=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
MODEL_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
V2=$MODEL_DIR/..
REPO=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
FEATURE_ROOT=$SPATIAL/features
: "${RUN_DIR:?set RUN_DIR}"
case "$ENCODER" in
    base)   ENCODER_JSON=$V2/encoder/ENCODER.json; DEF_BATCH=64 ;;
    so400m) ENCODER_JSON=$SPATIAL/encoders/so400m/ENCODER.json; DEF_BATCH=32 ;;
    *) echo "ENCODER must be base|so400m, got '$ENCODER'" >&2; exit 2 ;;
esac
case "$DATASET" in
    open_hard|inside_v2|toggled_v1) SAMPLES=$V2/train_sets/$DATASET/samples.parquet ;;
    *) SAMPLES=$DATASET ;;
esac
SAMPLES=$(realpath "$SAMPLES")
DEVICE=${DEVICE:-cuda}
SUBSET=${SUBSET:-0}
THREADS=${THREADS:-${SLURM_CPUS_PER_TASK:-8}}
DETERMINISM=${DETERMINISM:-strict}
EXTRACT_ARGS=${EXTRACT_ARGS:-}
if [[ $DEVICE == cuda ]]; then BATCH=${BATCH:-$DEF_BATCH}; WORKERS=${WORKERS:-6}; else BATCH=${BATCH:-8}; WORKERS=${WORKERS:-2}; fi
MAIN_THREADS=$(( THREADS - WORKERS )); (( MAIN_THREADS >= 1 )) || MAIN_THREADS=1

[[ -r "$SAMPLES" ]] || { echo "samples parquet not found: $SAMPLES" >&2; exit 2; }
[[ -r "$ENCODER_JSON" ]] || { echo "encoder json not found: $ENCODER_JSON" >&2; exit 2; }
[[ ! -e "$RUN_DIR" ]] || { echo "RUN_DIR exists, refusing to overwrite: $RUN_DIR" >&2; exit 2; }
mkdir -p "$RUN_DIR"/{home,tmp,code,logs} "$FEATURE_ROOT"
RUN_DIR=$(realpath "$RUN_DIR")

# shellcheck source=../../../encoder/env.sh
source "$V2/encoder/env.sh"
encoder_check
if ! command -v apptainer >/dev/null 2>&1; then module load tools/Singularity/latest; fi
ENC_SNAPSHOT=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['snapshot_path'])" "$ENCODER_JSON")
[[ -r "$ENC_SNAPSHOT/model.safetensors" ]] || { echo "missing snapshot $ENC_SNAPSHOT" >&2; exit 2; }

ts() { date '+%F %T'; }
echo "[$(ts)] spatial_pipeline ENCODER=$ENCODER DATASET=$DATASET DEVICE=$DEVICE SAMPLES=$SAMPLES SUBSET=$SUBSET" \
     "BATCH=$BATCH WORKERS=$WORKERS THREADS=$THREADS EXTRACT_ARGS='$EXTRACT_ARGS' RUN_DIR=$RUN_DIR" \
     "host=$(hostname) job=${SLURM_JOB_ID:-none} restart=${SLURM_RESTART_COUNT:-0}"

# ---- provenance + frozen code copy (host side). model/ files are copied read-only, never edited.
cp "$MODEL_DIR"/{common,extract_features}.py "$RUN_DIR/code/"
cp "$SPATIAL"/{extract_spatial,spatial_smoke}.py "$SPATIAL"/spatial_pipeline.sh "$SPATIAL"/spatial.sbatch "$RUN_DIR/code/"
cp "$ENCODER_JSON" "$RUN_DIR/code/ENCODER.json"
cp "$V2/encoder/env.sh" "$RUN_DIR/code/"
( cd "$RUN_DIR/code" && sha256sum ./* ) > "$RUN_DIR/code.sha256"
sha256sum "$SAMPLES" > "$RUN_DIR/samples.sha256"
{ git -C "$REPO" rev-parse HEAD; git -C "$REPO" status --porcelain -- predicate_classifier/verifier_v2 | head -50; } \
    > "$RUN_DIR/git_rev.txt" 2>&1 || true
apptainer --version > "$RUN_DIR/apptainer_version.txt" 2>&1 || true
stat -c '%n %s %Y' "$ENCODER_SIF" > "$RUN_DIR/sif_stat.txt"
env | grep -E '^(SLURM_|CUDA_VISIBLE)' | sort > "$RUN_DIR/slurm_env.txt" || true
printf '%s\n' "ENCODER=$ENCODER" "ENCODER_JSON=$ENCODER_JSON" "DATASET=$DATASET" "DEVICE=$DEVICE" "SAMPLES=$SAMPLES" \
    "SUBSET=$SUBSET" "EXTRACT_ARGS=$EXTRACT_ARGS" "BATCH=$BATCH" "WORKERS=$WORKERS" "THREADS=$THREADS" \
    "DETERMINISM=$DETERMINISM" > "$RUN_DIR/run_args.txt"
# Short TMPDIR for DataLoader AF_UNIX sockets (see model/run_pipeline.sh).
JOBTMP=$(mktemp -d /tmp/vsp_XXXXXX)
SMI_PID=
cleanup() { if [[ -n $SMI_PID ]]; then kill "$SMI_PID" 2>/dev/null || true; fi; rm -rf "$JOBTMP"; }
trap cleanup EXIT
if [[ $DEVICE == cuda ]]; then
    nvidia-smi > "$RUN_DIR/nvidia-smi.txt" 2>&1
    nvidia-smi --query-gpu=name,uuid,memory.total,driver_version --format=csv >> "$RUN_DIR/nvidia-smi.txt" 2>&1
    nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,memory.total --format=csv -l 30 \
        > "$RUN_DIR/logs/nvidia-smi-monitor.csv" 2>&1 &
    SMI_PID=$!
fi

# ---- container: encoder overlay + offline + determinism; writable = this run dir + spatial feature root only.
# SCRATCH_ROOT (ro) covers both HF caches (encoder/hf_cache and experiments/spatial/hf_cache); models load by path.
CODE=$RUN_DIR/code
CARGS=(--home "$RUN_DIR/home"
       --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro"
       --bind "$RUN_DIR:$RUN_DIR:rw"
       --bind "$FEATURE_ROOT:$FEATURE_ROOT:rw"
       "${ENCODER_APPTAINER_ARGS[@]}"
       --bind "$JOBTMP:$JOBTMP:rw"
       --env "TMPDIR=$JOBTMP" --env "MPLCONFIGDIR=$RUN_DIR/tmp/mpl"
       --env CUBLAS_WORKSPACE_CONFIG=:4096:8 --env PYTHONHASHSEED=0
       --env "OMP_NUM_THREADS=$MAIN_THREADS" --env "HF_HOME=$RUN_DIR/home/.cache/huggingface"
       --env "ENCODER_SNAPSHOT=$ENC_SNAPSHOT"
       --pwd "$CODE")
if [[ $DEVICE == cuda ]]; then
    CARGS=(--nv "${CARGS[@]}")
    if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then CARGS+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"); fi
fi
run_py() { apptainer exec "${CARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"; }

run_py - > "$RUN_DIR/versions.txt" 2>&1 <<'EOF'
import json, os, subprocess, sys
from common import runtime_info
print(json.dumps(runtime_info(), indent=1))
print("HF_HUB_OFFLINE", os.environ.get("HF_HUB_OFFLINE"), "TRANSFORMERS_OFFLINE", os.environ.get("TRANSFORMERS_OFFLINE"),
      "CUBLAS_WORKSPACE_CONFIG", os.environ.get("CUBLAS_WORKSPACE_CONFIG"))
print(subprocess.run([sys.executable, "-m", "pip", "list", "--disable-pip-version-check"], capture_output=True, text=True).stdout)
EOF
echo "[$(ts)] versions recorded ($RUN_DIR/versions.txt)"

SEL_ARGS=(--subset "$SUBSET")
# shellcheck disable=SC2206
SEL_ARGS+=($EXTRACT_ARGS)
FP16_ARG=(); [[ " $EXTRACT_ARGS " == *" --fp16-autocast "* ]] && FP16_ARG=(--fp16-autocast)
FEATURE_DIR=$(run_py extract_spatial.py --samples "$SAMPLES" --encoder-json "$CODE/ENCODER.json" \
              --feature-root "$FEATURE_ROOT" "${SEL_ARGS[@]}" --print-dir | tail -1)
echo "FEATURE_DIR=$FEATURE_DIR" | tee -a "$RUN_DIR/run_args.txt"
if [[ -s "$FEATURE_DIR/DONE.json" ]]; then
    echo "[$(ts)] $FEATURE_DIR/DONE.json exists -- nothing to do"; cp "$FEATURE_DIR/DONE.json" "$RUN_DIR/features_DONE.json"
    exit 0
fi

# Smoke with the determinism fallback of model/run_pipeline.sh: retry once with warn ONLY if strict mode failed on
# an op without a deterministic CUDA implementation; keep warn for the rest of this run; record it.
smoke_with_fallback() {  # $1 out subdir, $2 log name, rest: spatial_smoke.py args without --out/--determinism
    local out=$1 logn=$2; shift 2
    run_py spatial_smoke.py "$@" --out "$RUN_DIR/$out" --determinism "$DETERMINISM" 2>&1 | tee "$RUN_DIR/logs/$logn.log" || true
    if [[ ! -s "$RUN_DIR/$out/smoke_passed.json" && $DETERMINISM == strict ]] \
       && grep -q "does not have a deterministic implementation" "$RUN_DIR/logs/$logn.log"; then
        echo "[$(ts)] DETERMINISM FALLBACK in $out: strict mode hit a non-deterministic CUDA op; retrying with warn" \
            | tee -a "$RUN_DIR/DETERMINISM_FALLBACK.txt"
        DETERMINISM=warn; echo "DETERMINISM=warn (fallback, see DETERMINISM_FALLBACK.txt)" >> "$RUN_DIR/run_args.txt"
        [[ -e "$RUN_DIR/$out" ]] && mv "$RUN_DIR/$out" "$RUN_DIR/${out}_strict_failed"
        run_py spatial_smoke.py "$@" --out "$RUN_DIR/$out" --determinism warn 2>&1 | tee "$RUN_DIR/logs/${logn}_warn.log" || true
    fi
}

echo "[$(ts)] STAGE smoke (encoder + grids + memory probe at batch $BATCH + head determinism, $DEVICE)"
smoke_with_fallback smoke smoke --samples "$SAMPLES" --encoder-json "$CODE/ENCODER.json" --device "$DEVICE" \
    --batch-size "$BATCH" "${FP16_ARG[@]}"
[[ -s "$RUN_DIR/smoke/smoke_passed.json" ]] || { echo "[$(ts)] smoke did not pass -- aborting" >&2; exit 3; }

echo "[$(ts)] STAGE extract_spatial -> $FEATURE_DIR"
run_py extract_spatial.py --samples "$SAMPLES" --encoder-json "$CODE/ENCODER.json" --feature-root "$FEATURE_ROOT" \
    --device "$DEVICE" --batch-size "$BATCH" --workers "$WORKERS" --num-threads "$MAIN_THREADS" \
    --determinism "$DETERMINISM" "${SEL_ARGS[@]}" 2>&1 | tee "$RUN_DIR/logs/extract_spatial.log"
[[ -s "$FEATURE_DIR/DONE.json" ]] || { echo "[$(ts)] features incomplete: $FEATURE_DIR" >&2; exit 4; }
cp "$FEATURE_DIR/DONE.json" "$RUN_DIR/features_DONE.json"
echo "[$(ts)] DONE ENCODER=$ENCODER DATASET=$DATASET -> $FEATURE_DIR"
