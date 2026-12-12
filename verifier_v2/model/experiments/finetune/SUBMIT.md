# finetune: exact submit commands (nothing has been submitted; this node has no Slurm)

Pre-registration: `DESIGN.md`. Run everything from a **KOA login shell**. All paths are absolute-safe; every sbatch `unset`s `APPTAINER_BIND SINGULARITY_BIND`.

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune

# 0. sanity (read-only): plan exists, nothing of ours queued, partition limit allows --time=04:00:00, disk for the 27.4 GB cache
cat plan/PLAN.json | head -5
squeue -u "$USER" -n ft-cache,ft-baseline,ft-smoke,ft-train
sinfo -p kill-shared -o "%P %l %D %G" | head -3        # if the time limit is < 4:00:00, edit #SBATCH --time in smoke/train_gpu.sbatch (resumable) before step 3
df -h . | tail -1
```

## The chain (3 submissions; the CPU jobs run in parallel, the GPU smoke gates the GPU array)

```bash
cache=$(sbatch --parsable cache_cpu.sbatch);                       cache=${cache%%;*}     # CPU, 8 cpu / 16G, ~15-40 min (estimate)
base=$(sbatch --parsable baseline_cpu.sbatch);                     base=${base%%;*}      # CPU array 0-3, 3 cpu / 24G each, ~30-45 min (estimate)
smoke=$(sbatch --parsable --dependency=afterok:${cache}:${base} smoke_gpu.sbatch); smoke=${smoke%%;*}   # GPU, ~5-10 min: CUDA smoke FIRST
train=$(sbatch --parsable --dependency=afterok:${smoke} train_gpu.sbatch);         train=${train%%;*}   # GPU array 0-7, 4 h each, 0.5-1.5 h expected
echo "cache=$cache base=$base smoke=$smoke train=$train"
```

`afterok` on an array id waits for every task. If the smoke fails (non-zero exit) the train array never starts (`DependencyNeverSatisfied`; `scancel $train`).
To look at the smoke before committing the 8 GPU tasks, submit the first three lines, wait, read `runs/smoke/<job>/smoke_passed.json`
(`train.max_reserved_gib`, `train.img_per_s_median`, `eval.img_per_s`, `checks.step0_cosine_*`), then submit the last line without `--dependency`.

Array task id → run: `0-3` = `last4_lr1e-5` folds 0-3, `4-7` = `last4_lr3e-5` folds 0-3. Run one only: `sbatch --array=5 train_gpu.sbatch`.
Concurrency cap (if the queue is tight): `sbatch --array=0-7%2 ...`.

## Monitor

```bash
squeue -u "$USER" -n ft-cache,ft-baseline,ft-smoke,ft-train
tail -f logs/slurm-ft-train-${train}_4.log                     # task 4; training loss / img/s every 50 steps
cat runs/main/last4_lr3e-5/fold0/log.jsonl | tail -3           # same, machine-readable (loss, img/s, peak GPU GiB)
ls runs/main/*/fold*/DONE.json                                  # finished runs
sacct -j ${train} -o JobID,State,Elapsed,MaxRSS,ExitCode
```

## Failure / restart

- Preempted or timed out (`--requeue`, resumable): do nothing for preemption; for a timeout resubmit only the unfinished ids: `sbatch --array=<ids> train_gpu.sbatch`.
  The run resumes from `ckpt.pt` (≤ 400 steps lost). A finished run (`DONE.json`) exits immediately. `definition.json` refuses a resume whose config, data or code changed.
- Smoke aborts for memory (`reserved ≥ 14 GiB`): `sbatch --export=ALL,BATCH=16 smoke_gpu.sbatch`, then the train array with the same `--export=ALL,BATCH=16`
  (a recorded deviation; do not mix batch sizes across the folds of one config).
- `Illegal instruction` on a CPU node (no AVX2): resubmit; the baseline resumes per (fold, b1/b2).
- Cache job: re-running it skips finished units; a changed plan makes it refuse (it never overwrites).
- Do NOT delete `runs/` or `cache/` to "retry": move them aside. The experiment must be re-runnable only with a new folder name.

## After all 8 `DONE.json` exist (CPU, a minute; no GPU)

```bash
bash pyrun.sh ft.py report --out results/main        # refuses to overwrite a non-empty --out
less results/main/RESULTS.md
```

The report applies the decision rules fixed in `DESIGN.md` (selection, rule 1 vs b2, rule 2 visually verified, rule 3 precision control) and lists every candidate.
It never touches the held-out tasks. Nothing is committed or pushed.

## What was and was not verified before handing over

See `CPU_VERIFY.log` (ends with `CPU_VERIFY_OK`) and `DESIGN.md` "Cost estimates". Verified on CPU with the real encoder: plan reproducible, cached crops == processor output
(max |diff| ~1e-7), untouched tower reproduces the cached embeddings (cosine 1.000000), real backward/optimiser step moves only the unfrozen layers, checkpoint/resume equals an
uninterrupted run, report code on synthetic outputs. **Not verifiable on this node (no GPU): fp16 autocast + GradScaler, CUDA memory (≈ 8 GB allocated is an analytic estimate),
throughput (≈ 33 img/s fp32-scaled / 50–100 img/s fp16 assumed), full-size cache build time, full-size baseline time.** The smoke job measures the first three.
