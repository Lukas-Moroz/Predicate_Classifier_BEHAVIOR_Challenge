#!/bin/bash
# verifier_v2/grounding/run_detect.sh -- detector over every row of the datasets -> detection caches -> detector-crop
# samples tables. Used by detect.sbatch (DEVICE=cuda) and by cpu_verify.sh (DEVICE=cpu, ROWS_DIR subset).
#
# Env (all optional except RUN_DIR):
#   RUN_DIR     per-invocation dir (must not exist): frozen code copy, provenance, smoke, logs
#   DEVICE      cuda | cpu (default cuda)
#   DETECTOR_NAME owlv2 | gdino (default: env.sh default = the dev-sample selection)
#   DATASETS    space-separated subset of "open_hard inside_v2 toggled_v1" (default: all three)
#   CACHE_ROOT  detection caches   (default grounding/cache/<name>_<rev8>; RESUMABLE: finished chunks are skipped)
#   SETS_ROOT   detector-crop sets (default grounding/detector_sets/<name>_<rev8>; an existing set is never rewritten)
#   ROWS_DIR    dir with rows_<dataset>.parquet (sample_id) to restrict rows (CPU verification); default all rows
#   BATCH (cuda 8 / cpu 4), WORKERS (cuda 6 / cpu 1), THREADS (main-process torch threads; cuda 2 / cpu 6),
#   CHUNK (frames per resumable chunk; default 1000), TAU / PAIR_RULE (default: dev_sample/eval/summary.json)
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
G=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding
V2=$(dirname "$G")
SCRATCH_ROOT=/mnt/lustre/koa/scratch/lmoroz
: "${RUN_DIR:?set RUN_DIR}"
DEVICE=${DEVICE:-cuda}
# shellcheck source=env.sh
source "$G/env.sh"
grounding_check
if ! command -v apptainer >/dev/null 2>&1; then module load tools/Singularity/latest; fi
DATASETS=${DATASETS:-open_hard inside_v2 toggled_v1}
TAG=${DETECTOR_NAME}_${DETECTOR_REVISION:0:8}
CACHE_ROOT=${CACHE_ROOT:-$G/cache/$TAG}
SETS_ROOT=${SETS_ROOT:-$G/detector_sets/$TAG}
CHUNK=${CHUNK:-1000}
if [[ $DEVICE == cuda ]]; then BATCH=${BATCH:-8}; WORKERS=${WORKERS:-6}; THREADS=${THREADS:-2}
else BATCH=${BATCH:-4}; WORKERS=${WORKERS:-1}; THREADS=${THREADS:-6}; fi
[[ ! -e "$RUN_DIR" ]] || { echo "RUN_DIR exists, refusing to overwrite: $RUN_DIR" >&2; exit 2; }
mkdir -p "$RUN_DIR"/{home,code,logs} "$CACHE_ROOT" "$SETS_ROOT"
RUN_DIR=$(realpath "$RUN_DIR")
ts() { date -u '+%F %T'; }
echo "[$(ts)] run_detect DEVICE=$DEVICE DETECTOR=$TAG DATASETS='$DATASETS' CACHE_ROOT=$CACHE_ROOT SETS_ROOT=$SETS_ROOT" \
     "ROWS_DIR=${ROWS_DIR:-all} BATCH=$BATCH WORKERS=$WORKERS THREADS=$THREADS CHUNK=$CHUNK host=$(hostname)" \
     "job=${SLURM_JOB_ID:-none}"

# ---- frozen code + provenance (the job runs RUN_DIR/code, incl. a copy of model/common.py)
cp "$G"/{gcommon,detector,detect_frames,croprule,make_detector_crops,smoke}.py "$G"/{env.sh,run_detect.sh,detect.sbatch} \
   "$RUN_DIR/code/"
cp "$V2/model/common.py" "$RUN_DIR/code/common.py"
[[ -f "$G/dev_sample/eval/summary.json" ]] && cp "$G/dev_sample/eval/summary.json" "$RUN_DIR/code/selection_summary.json"
( cd "$RUN_DIR/code" && sha256sum ./* ) > "$RUN_DIR/code.sha256"
{ git -C "$V2" rev-parse HEAD; git -C "$V2" status --porcelain -- grounding | head -30; } > "$RUN_DIR/git_rev.txt" 2>&1 || true
stat -c '%n %s %Y' "$GROUNDING_SIF" > "$RUN_DIR/sif_stat.txt"
env | grep -E '^(SLURM_|CUDA_VISIBLE)' | sort > "$RUN_DIR/slurm_env.txt" || true
JOBTMP=$(mktemp -d /tmp/vv2g_XXXXXX)   # short TMPDIR for DataLoader AF_UNIX sockets
SMI_PID=
cleanup() { if [[ -n $SMI_PID ]]; then kill "$SMI_PID" 2>/dev/null || true; fi; rm -rf "$JOBTMP"; }
trap cleanup EXIT
if [[ $DEVICE == cuda ]]; then
    nvidia-smi > "$RUN_DIR/nvidia-smi.txt" 2>&1 || true
    nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,memory.total --format=csv -l 60 \
        > "$RUN_DIR/logs/nvidia-smi-monitor.csv" 2>&1 &
    SMI_PID=$!
fi

CARGS=(--home "$RUN_DIR/home"
       --bind "$SCRATCH_ROOT:$SCRATCH_ROOT:ro"
       --bind "$RUN_DIR:$RUN_DIR:rw"
       --bind "$CACHE_ROOT:$CACHE_ROOT:rw"
       --bind "$SETS_ROOT:$SETS_ROOT:rw"
       "${GROUNDING_APPTAINER_ARGS[@]}"
       --bind "$JOBTMP:$JOBTMP:rw" --env "TMPDIR=$JOBTMP"
       --env PYTHONHASHSEED=0 --env "OMP_NUM_THREADS=$THREADS"
       --pwd "$RUN_DIR/code")
if [[ $DEVICE == cuda ]]; then
    CARGS=(--nv "${CARGS[@]}")
    if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then CARGS+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"); fi
fi
run_py() { apptainer exec "${CARGS[@]}" "$GROUNDING_SIF" "$GROUNDING_PYTHON" -Bu "$@"; }

# ---- smoke on the target device (fails the job early if CUDA / offline load / decode is broken)
first=${DATASETS%% *}
echo "[$(ts)] smoke ($DEVICE)"
run_py smoke.py "$DETECTOR_SNAPSHOT" "$V2/train_sets/$first/samples.parquet" "$DEVICE" "$RUN_DIR/smoke.json" \
    > "$RUN_DIR/logs/smoke.log" 2>&1 || { cat "$RUN_DIR/logs/smoke.log"; echo "SMOKE FAILED" >&2; exit 3; }
{ grep -v -i warn "$RUN_DIR/logs/smoke.log" || true; } | tail -40

SEL=()
[[ -n ${TAU:-} ]] && SEL+=(--tau "$TAU")
[[ -n ${PAIR_RULE:-} ]] && SEL+=(--pair-rule "$PAIR_RULE")
for ds in $DATASETS; do
    SAMPLES=$V2/train_sets/$ds/samples.parquet
    ROWS=()
    [[ -n ${ROWS_DIR:-} ]] && ROWS=(--rows "$ROWS_DIR/rows_$ds.parquet")
    echo "[$(ts)] detect $ds"
    run_py detect_frames.py --samples "$SAMPLES" "${ROWS[@]}" --out "$CACHE_ROOT/$ds" --snapshot "$DETECTOR_SNAPSHOT" \
        --device "$DEVICE" --batch "$BATCH" --workers "$WORKERS" --chunk-frames "$CHUNK" --threads "$THREADS" \
        2>&1 | { grep -v -i warn || true; } | tee -a "$RUN_DIR/logs/detect_$ds.log"
    [[ -f "$CACHE_ROOT/$ds/DONE.json" ]] || { echo "detection of $ds incomplete" >&2; exit 4; }
    if [[ -e "$SETS_ROOT/$ds" ]]; then
        echo "[$(ts)] $SETS_ROOT/$ds exists -> not rewritten"
    else
        echo "[$(ts)] crops $ds"
        run_py make_detector_crops.py --samples "$SAMPLES" "${ROWS[@]}" --cache "$CACHE_ROOT/$ds" \
            --out "$SETS_ROOT/$ds" "${SEL[@]}" 2>&1 | { grep -v -i warn || true; } | tee -a "$RUN_DIR/logs/crops_$ds.log"
    fi
done
echo "[$(ts)] run_detect finished OK"
