#!/bin/bash
# CPU verification on the dev node (no GPU, no Slurm). Exercises exactly run_pipeline.sh with DEVICE=cpu.
#   A  dev_samples.parquet  MODE=all   subset 200, 3 epochs
#   B  real samples.parquet MODE=extract subset 240 (all 4 splits incl. test_heldout_task), then
#      B2 MODE=train from the cached features (the recommended "extract on GPU, train on CPU" path)
#   C  resume test on B's feature dir: archive DONE/features.pt + one chunk, re-run extract -> only that chunk
#      is recomputed; compare against the archived chunk
#   D  re-run extract on a complete dir -> no-op
# Log: CPU_VERIFY.log (stdout of this script).
set -euo pipefail
M=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
STAMP=$(date +%Y%m%d-%H%M%S)
R=${R:-$M/runs/cpu_verify_$STAMP}
mkdir -p "$R"
export DEVICE=cpu THREADS=12 BATCH=8 WORKERS=2 BOOTSTRAP=200 EPOCHS=3
banner() { echo; echo "================ $* ($(date '+%F %T')) ================"; }
STAGES=" ${STAGES:-A B B2 C D} "
want() { [[ $STAGES == *" $1 "* ]]; }

want A && { banner "A: dev_samples.parquet, MODE=all, SUBSET=200"
RUN_DIR=$R/A_dev_all SAMPLES=$M/dev_samples.parquet SUBSET=200 bash "$M/run_pipeline.sh" all; }

want B && { banner "B: real samples.parquet, MODE=extract, SUBSET=240"
RUN_DIR=$R/B_real_extract SAMPLES=$M/../data/samples.parquet SUBSET=240 bash "$M/run_pipeline.sh" extract; }

want B2 && { banner "B2: real samples.parquet, MODE=train from cached features"
RUN_DIR=$R/B2_real_train SAMPLES=$M/../data/samples.parquet SUBSET=240 bash "$M/run_pipeline.sh" train; }

if want C; then banner "C: resume test (archive DONE.json, features.pt and chunk_0001, re-run extract)"
FD=$M/features/5f29bf0102510014_sub240
ARCH=$R/C_resume_archive
mkdir -p "$ARCH"
mv "$FD/DONE.json" "$FD/features.pt" "$FD/features.json" "$ARCH/"
mv "$FD/chunks/chunk_0001.pt" "$ARCH/"
RUN_DIR=$R/C_resume SAMPLES=$M/../data/samples.parquet SUBSET=240 bash "$M/run_pipeline.sh" extract
grep -E "todo=|chunk [0-9]+ saved|resumed" "$R/C_resume/logs/extract_features.log"
source "$M/../encoder/env.sh"
apptainer exec --bind "$R:$R" "${ENCODER_APPTAINER_ARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu - "$FD" "$ARCH" <<'EOF'
import sys, torch
fd, arch = sys.argv[1], sys.argv[2]
a = torch.load(f"{arch}/chunk_0001.pt", weights_only=False); b = torch.load(f"{fd}/chunks/chunk_0001.pt", weights_only=False)
assert a["sample_id"] == b["sample_id"]
d = (a["img_emb"] - b["img_emb"]).abs().max().item()
print(f"resume check: recomputed chunk_0001 ({len(a['sample_id'])} rows) vs original: max |diff| = {d:.3e}; bitwise equal = {torch.equal(a['img_emb'], b['img_emb'])}")
fa = torch.load(f"{arch}/features.pt", weights_only=False); fb = torch.load(f"{fd}/features.pt", weights_only=False)
assert fa["sample_id"] == fb["sample_id"]
print(f"resume check: reassembled features.pt vs original: max |diff| = {(fa['img_emb'] - fb['img_emb']).abs().max().item():.3e}; "
      f"text emb equal = {torch.equal(fa['txt_emb'], fb['txt_emb'])}; resumed flag = {fb['resumed_from_existing_chunks']}")
EOF
fi

want D && { banner "D: re-run extract on a complete feature dir (expect no-op)"
RUN_DIR=$R/D_noop SAMPLES=$M/../data/samples.parquet SUBSET=240 bash "$M/run_pipeline.sh" extract 2>&1 | grep -E "nothing to do|DONE|FEATURE_DIR"; }

banner "SUMMARY"
for d in A_dev_all B2_real_train; do [[ -d $R/$d ]] || continue; echo "--- $d/eval/metrics.md (head)"; sed -n 1,40p "$R/$d/eval/metrics.md"; done
echo "CPU_VERIFY_OK $R"
