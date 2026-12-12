#!/usr/bin/env bash
set -u
cd -- "$(dirname -- "$0")/.."
exec 9> evidence/enriched_inventory.lock
flock -n 9 || exit 1
runtime=(
    apptainer exec
    --env SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
    --env SSL_CERT_DIR=/etc/ssl/certs
    /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
    /opt/conda/envs/behavior/bin/python -B
)
marker_rate=4
annotation_args=(--workers 8 --requests-per-second 4)
if [[ -n "${1:-}" ]]; then
    git --git-dir="$1" cat-file -e '4f50b44796641a4d526a19d9aeadc8aa51e2f2c2^{commit}' || exit 1
    marker_rate=8
    annotation_args=(--annotation-git-dir "$1")
fi

"${runtime[@]}" scripts/enrich_inventory.py markers --workers 32 --requests-per-second "$marker_rate" \
    >> evidence/enriched_markers_run.log 2>&1 &
marker_pid=$!
"${runtime[@]}" scripts/enrich_inventory.py annotations "${annotation_args[@]}" \
    >> evidence/enriched_annotations_run.log 2>&1 &
annotation_pid=$!
wait "$marker_pid"
marker_status=$?
wait "$annotation_pid"
annotation_status=$?
printf 'Collectors exited: markers=%s annotations=%s\n' "$marker_status" "$annotation_status"
"${runtime[@]}" scripts/build_enriched_inventory.py
status=$?
if (( status != 0 )); then
    "${runtime[@]}" scripts/build_enriched_inventory.py --partial
fi
exit "$status"
