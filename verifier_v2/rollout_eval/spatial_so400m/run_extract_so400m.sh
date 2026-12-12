#!/bin/bash
# so400m pooled-embedding extraction for a rollout table (JPEG). Body of extract_so400m.sbatch, or a CPU test:
#   RUN_DIR=<new dir> SAMPLES=<rollout_eval/tables/x/samples.parquet> DEVICE=cuda|cpu [SUBSET=N] bash run_extract_so400m.sh
# Unchanged rollout_eval/extract_features_jpeg.py with --encoder-json = experiments/spatial/encoders/so400m/ENCODER.json and
# --feature-root = spatial_so400m/features (resumable chunks; DONE.json when complete).
set -euo pipefail
H=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/spatial_so400m
E_=$(dirname "$H"); V2=$(dirname "$E_"); SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
ENC=$V2/model/experiments/spatial/encoders/so400m/ENCODER.json
: "${RUN_DIR:?set RUN_DIR}"; : "${SAMPLES:?set SAMPLES}"
DEVICE=${DEVICE:-cuda}; SUBSET=${SUBSET:-0}
THREADS=${THREADS:-${SLURM_CPUS_PER_TASK:-8}}
if [[ $DEVICE == cuda ]]; then BATCH=${BATCH:-32}; WORKERS=${WORKERS:-6}; else BATCH=${BATCH:-4}; WORKERS=${WORKERS:-2}; fi
MAIN_THREADS=$(( THREADS - WORKERS )); (( MAIN_THREADS >= 1 )) || MAIN_THREADS=1
SAMPLES=$(realpath "$SAMPLES")
[[ ! -e "$RUN_DIR" ]] || { echo "RUN_DIR exists: $RUN_DIR" >&2; exit 2; }
mkdir -p "$RUN_DIR"/{home,code,logs} "$H/features"
source "$V2/encoder/env.sh"; encoder_check
command -v apptainer >/dev/null 2>&1 || module load tools/Singularity/latest
cp "$E_/extract_features_jpeg.py" "$V2"/model/common.py "$ENC" "$V2/encoder/env.sh" "$RUN_DIR/code/"
( cd "$RUN_DIR/code" && sha256sum ./* ) > "$RUN_DIR/code.sha256"; sha256sum "$SAMPLES" > "$RUN_DIR/samples.sha256"
JOBTMP=$(mktemp -d /tmp/vroll_so4_XXXXXX); trap 'rm -rf "$JOBTMP"' EXIT
CARGS=(--home "$RUN_DIR/home" --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro" --bind "$RUN_DIR:$RUN_DIR:rw" --bind "$H/features:$H/features:rw"
       "${ENCODER_APPTAINER_ARGS[@]}" --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP" --env CUBLAS_WORKSPACE_CONFIG=:4096:8
       --env PYTHONHASHSEED=0 --env "OMP_NUM_THREADS=$MAIN_THREADS" --pwd "$E_")
[[ $DEVICE == cuda ]] && { CARGS=(--nv "${CARGS[@]}"); [[ -n ${CUDA_VISIBLE_DEVICES:-} ]] && CARGS+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"); nvidia-smi > "$RUN_DIR/nvidia-smi.txt" 2>&1 || true; }
run_py() { apptainer exec "${CARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"; }
if [[ $DEVICE == cuda ]]; then
    run_py -c "import torch; assert torch.cuda.is_available(), 'CUDA not available'; print('cuda ok', torch.cuda.get_device_name(0))" || { echo "CUDA smoke failed" >&2; exit 3; }
fi
echo "[$(date -u '+%F %T')] so400m extract DEVICE=$DEVICE SAMPLES=$SAMPLES SUBSET=$SUBSET host=$(hostname) job=${SLURM_JOB_ID:-none}"
run_py "$E_/extract_features_jpeg.py" --samples "$SAMPLES" --encoder-json "$ENC" --feature-root "$H/features" --device "$DEVICE" \
    --batch-size "$BATCH" --workers "$WORKERS" --num-threads "$MAIN_THREADS" --subset "$SUBSET" 2>&1 \
    | { grep -v -i warn || true; } | tee "$RUN_DIR/logs/extract.log"
grep -q "^saved \|features already complete" "$RUN_DIR/logs/extract.log" || { echo "extraction did not finish" >&2; exit 4; }
echo "[$(date -u '+%F %T')] done"
