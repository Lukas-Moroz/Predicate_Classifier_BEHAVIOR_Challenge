#!/bin/bash
# CPU verification of the whole pipeline on a TINY subset (no GPU, no Slurm needed; ~15-20 min on 10 CPUs). Writes only under verify/final/.
# Proves: plan reproducible; cached crops == SiglipImageProcessor; baseline stage runs; untouched tower reproduces the cached SigLIP embeddings;
# training steps run, only the unfrozen layers move; checkpoint/resume (incl. DataLoader workers) gives the same logits as an uninterrupted run;
# the report code runs on SYNTHETIC outputs. NOT proven here (no GPU on this node): fp16 autocast / GradScaler / CUDA memory and speed -> smoke_gpu.sbatch.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
V=$PWD/verify/final; [[ -e $V ]] && { echo "$V exists; move it first"; exit 2; }; mkdir -p "$V"
export OMP_NUM_THREADS=10
echo "== 1 plan idempotent"; bash pyrun.sh ft.py plan
echo "== 2 tiny crop cache (48 rows) + bit-exact check vs processor"
bash pyrun.sh build_cache.py --out "$V/cache" --max-rows 48 --workers 6 --verify 12
echo "== 3 baseline stage, fold 0, tiny (test hooks)"
bash pyrun.sh ft.py baseline --fold 0 --out "$V/baseline" --threads 6 --test-epochs 2 --test-max-rows 3000
echo "== 4 CPU smoke"
COMMON=(--device cpu --amp off --batch 4 --eval-batch 4 --cache "$V/cache" --baseline "$V/baseline" --fold 0 --config last4_lr3e-5)
bash pyrun.sh ft.py smoke "${COMMON[@]}" --workers 0 --steps 2 --check-rows 4 --eval-rows 8 --out "$V/smoke"
echo "== 5 train: interrupted at step 5, then resumed (2 DataLoader workers)"
TR=(train "${COMMON[@]}" --ckpt-every 3 --log-every 3)
bash pyrun.sh ft.py "${TR[@]}" --workers 0 --runs "$V/runs_resumed" --max-steps 5
bash pyrun.sh ft.py "${TR[@]}" --workers 2 --runs "$V/runs_resumed"
echo "== 6 train: uninterrupted reference"
bash pyrun.sh ft.py "${TR[@]}" --workers 0 --runs "$V/runs_ref"
cat > "$V/cmp.py" <<PY
import json, numpy as np
b = "$V/"
worst = 0.0
for e in range(4):
    x = np.load(b + f"runs_resumed/last4_lr3e-5/fold0/logits_ep{e}.npy"); y = np.load(b + f"runs_ref/last4_lr3e-5/fold0/logits_ep{e}.npy")
    d = float(np.abs(x - y).max()); worst = max(worst, d); print(f"epoch {e}: max|resumed - uninterrupted| = {d:.3e}")
dn = json.load(open(b + "runs_resumed/last4_lr3e-5/fold0/DONE.json")); print("resumed_at_least_once:", dn["resumed_at_least_once"], "invocations:", dn["invocations"])
e0 = np.load(b + "runs_ref/last4_lr3e-5/fold0/logits_ep0.npy"); e3 = np.load(b + "runs_ref/last4_lr3e-5/fold0/logits_ep3.npy")
print("training moved the logits: max|ep3-ep0| =", float(np.abs(e3 - e0).max()))
assert worst < 1e-3 and dn["resumed_at_least_once"] and np.abs(e3 - e0).max() > 1e-4
PY
bash pyrun.sh "$V/cmp.py"
echo "== 7 report code on SYNTHETIC outputs"
bash pyrun.sh verify_fake_report.py "$V/fake"
bash pyrun.sh ft.py report --baseline "$V/fake/baseline" --runs "$V/fake/runs_main" --out "$V/fake/report"
head -20 "$V/fake/report/RESULTS.md"
echo "== 8 syntax of the sbatch files"; for f in cache_cpu baseline_cpu smoke_gpu train_gpu; do bash -n $f.sbatch && echo "$f.sbatch ok"; done
echo CPU_VERIFY_OK
