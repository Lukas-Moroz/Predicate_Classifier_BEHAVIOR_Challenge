#!/bin/bash
# CPU verification of finetune_v2 on TINY subsets (no GPU/Slurm). Writes plan/ (deterministic, data counts only) and verify/ only.
# (A) plan; tiny crop cache bit-exact vs processor; baseline tiny; CPU smoke (warm-up-aware); tiny train; report (strict) on SYNTHETIC outputs.
# (B) refit head stage tiny (test hooks); refit train tiny (fold -1, max-steps); held-out guard refuses without the flag.
# NOT proven (no GPU here): fp16/CUDA memory/speed -> smoke_gpu.sbatch and the in-job smoke.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
V=$PWD/verify/cpu; [[ -e $V ]] && { echo "$V exists; move it first"; exit 2; }; mkdir -p "$V"
export OMP_NUM_THREADS=4
echo "== A1 plan (+ idempotent rerun)"; bash pyrun.sh ft.py plan; bash pyrun.sh ft.py plan
echo "== A2 tiny crop cache (40 rows) + bit-exact check"; bash pyrun.sh build_cache.py --out "$V/cache" --max-rows 40 --workers 4 --verify 10
echo "== A3 baseline fold 0 tiny"; bash pyrun.sh ft.py baseline --fold 0 --out "$V/baseline" --threads 3 --test-epochs 2 --test-max-rows 2000
echo "== A4 CPU smoke (warm-up-aware, 3 steps)"
C=(--device cpu --amp off --batch 4 --eval-batch 4 --cache "$V/cache" --baseline "$V/baseline" --fold 0 --config last4_lr1e-5)
bash pyrun.sh ft.py smoke "${C[@]}" --workers 0 --steps 3 --check-rows 4 --eval-rows 8 --out "$V/smoke"
echo "== A5 tiny train (max 3 steps)"; bash pyrun.sh ft.py train "${C[@]}" --workers 0 --runs "$V/runs" --max-steps 3 --ckpt-every 2 --log-every 1
echo "== A6 report (strict thresholds) on SYNTHETIC outputs"
bash pyrun.sh verify_fake_report.py "$V/fake"
bash pyrun.sh ft.py report --baseline "$V/fake/baseline" --runs "$V/fake/runs_main" --out "$V/fake/report"
head -14 "$V/fake/report/RESULTS.md"
echo "== B1 held-out guard refuses without the flag"
bash pyrun.sh refit.py heldout --device cpu > "$V/heldout_guard.txt" 2>&1 || true
if grep -q "rerun with --i-confirm-heldout" "$V/heldout_guard.txt" && [[ ! -e results/heldout ]]; then echo "guard OK"; else echo "GUARD FAILED"; exit 1; fi
echo "== B2 refit thresholds readable"; bash pyrun.sh -c 'import refit, json; print(json.dumps(refit.thresholds()))'
echo "== B3 refit heads (REAL, CPU, pool only; skipped if done)"; OMP_NUM_THREADS=3 bash pyrun.sh refit.py head --threads 3
echo "== B4 refit train tiny on CPU (fold -1, max 2 steps, under verify/)"
bash pyrun.sh refit.py train --device cpu --amp off --batch 4 --eval-batch 4 --workers 0 --max-steps 2 --ckpt-every 1 --log-every 1 --runs-override "$V/refit_runs"
echo "== syntax"; for f in *.sbatch submit.sh; do bash -n $f && echo "$f ok"; done
echo CPU_VERIFY_OK
