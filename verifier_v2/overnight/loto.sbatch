#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
V=$1
encoder=$2
out=$V/overnight/$encoder/loto
mkdir -p "$out/home"
[[ ! -f $out/READY ]] || exit 0
samples=$V/overnight/open_v3/work/samples_v3.parquet
hash=$(sha256sum "$samples")
features=$V/overnight/$encoder/features/${hash:0:16}
[[ -f $features/DONE.json ]]
source "$V/encoder/env.sh"
encoder_check
command -v apptainer >/dev/null || module load tools/Singularity/latest
run_py() {
  apptainer exec --writable-tmpfs --home "$out/home" \
    --bind "/mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz:ro" --bind "$out:$out:rw" \
    "${ENCODER_APPTAINER_ARGS[@]}" --env PYTHONHASHSEED=0 --env OMP_NUM_THREADS=1 \
    "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"
}
run_py "$V/model/experiments/open_v2_loto/loto_open_v2.py" run \
  --sources "$features/features.pt::$samples" --out "$out" --workers 2 --threads 3
run_py "$V/overnight/report.py" "$out"
touch "$out/READY"
