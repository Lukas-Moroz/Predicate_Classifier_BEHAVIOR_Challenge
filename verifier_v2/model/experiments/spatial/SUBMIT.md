# experiments/spatial: how to submit the GPU extraction jobs (PROTOCOL_V3 experiment 2)

Everything below was prepared and run end to end on CPU on the dev node (cn-03-33-01, no GPU, no Slurm); see §4
and `CPU_VERIFY.log`. GPU jobs run the same `spatial_pipeline.sh` with `DEVICE=cuda` and no subset.
Six independent jobs: {base, so400m} × {open_hard, inside_v2, toggled_v1}, each with its own stable feature dir,
so all can run in parallel. This folder only extracts features; LOTO training is done by another agent.

## 1. Submit (from a KOA login shell)

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
squeue -u "$USER" -o "%.10i %.30j %.8T %.10M"     # nothing named spatial-* should be queued already
bash submit_all.sh                                 # prints the six sbatch commands (dry run)
bash submit_all.sh --submit                        # submits all six (skips dirs with DONE.json / jobs already queued)
# or only one encoder:  bash submit_all.sh --submit base   |   bash submit_all.sh --submit so400m
```

The six commands it submits (exactly):

```bash
SP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
sbatch --job-name=spatial-base-open_hard     --time=02:00:00 $SP/spatial.sbatch base   open_hard
sbatch --job-name=spatial-base-inside_v2     --time=01:30:00 $SP/spatial.sbatch base   inside_v2
sbatch --job-name=spatial-base-toggled_v1    --time=00:45:00 $SP/spatial.sbatch base   toggled_v1
sbatch --job-name=spatial-so400m-open_hard   --time=08:00:00 $SP/spatial.sbatch so400m open_hard
sbatch --job-name=spatial-so400m-inside_v2   --time=05:00:00 $SP/spatial.sbatch so400m inside_v2
sbatch --job-name=spatial-so400m-toggled_v1  --time=01:30:00 $SP/spatial.sbatch so400m toggled_v1
```

`spatial.sbatch` requests: partition kill-shared, `--gres=gpu:NV-RTX5000:1` (16 GiB), 8 CPUs (6 decode workers +
main), 32G RAM, `--requeue`, `--open-mode=append`; it `unset`s `APPTAINER_BIND SINGULARITY_BIND` and runs
`spatial_pipeline.sh ENCODER DATASET` with `DEVICE=cuda SUBSET=0`. If the partition rejects an 8 h `--time`, lower
it: a timeout is safe (resubmit = resume), only slower.

**Optional env** (`sbatch --export=ALL,VAR=... spatial.sbatch ...`): `BATCH` (default base 64 / so400m 32),
`WORKERS` (6), `DETERMINISM=warn`, `EXTRACT_ARGS` = `--stride 2` | `--max-per-split N` (safety valves, own dir
tag) | `--fp16-autocast` (so400m speed-up if time is short; own `_fp16` dir tag, recorded; not used by default
so both encoders are fp32 like v1/v2).

## 2. Expected runtime and memory per job

| job | rows | throughput (RTX 5000, fp32) | extract time | + startup | `--time` | GPU memory | host RAM |
|---|---|---|---|---|---|---|---|
| base open_hard | 94,753 | **58.7 img/s measured** (v1/v2 jobs 15691820/15691831, same encoder/batch, GPU-bound) | ~27 min | ~5 min | 2 h | ~3.9 GiB measured in v1/v2 (batch 64) | < 8 GB |
| base inside_v2 | 56,765 | same | ~16 min | ~5 min | 1.5 h | same | < 8 GB |
| base toggled_v1 | 9,905 | same (56.0 measured) | ~3 min | ~5 min | 45 min | same | < 8 GB |
| so400m open_hard | 94,753 | **~10 img/s estimated** (6.0× base MACs: 332 vs 55 GMAC/img; CPU ratio measured 5.6×) | ~2.7 h | ~6 min | 8 h | **~7 GiB estimated** at batch 32 (weights 3.5 GB fp32 + ~90 MB/img eager-attention activations) | < 12 GB |
| so400m inside_v2 | 56,765 | same | ~1.6 h | ~6 min | 5 h | same | < 12 GB |
| so400m toggled_v1 | 9,905 | same | ~17 min | ~6 min | 1.5 h | same | < 12 GB |

- The pooled forward is the same computation as v1/v2 (the only extra GPU work is two `adaptive_avg_pool2d`
  on the tokens), so the base rate should match the measured 58.7 img/s; extra host work per batch is a
  2–4 MB memmap write. Decode (161 crops/s with 6 workers, measured in v1) is not the bottleneck.
- so400m memory: the smoke **measures** peak memory at the job's batch before extracting
  (`smoke/smoke_passed.json: probe_cuda_max_allocated_gib`); a CUDA OOM aborts with exit 3 and a message
  "lower BATCH". Estimate check: the same model gives 4.1 GiB for base at batch 64 vs 3.9 GiB measured.
  On CPU (fp32), so400m peaked at 4.1 GB RSS at batch 8 (load check) and 3.72 GiB at batch 32 (CPU_VERIFY stage M; CPU allocator, not comparable 1:1 with CUDA).
  Batch 64 would also fit (~10 GiB est.), but 32 keeps margin; fp16 autocast would roughly halve activations.
- Storage written: base 3.2 / 1.9 / 0.33 GB, so400m 4.8 / 2.9 / 0.50 GB (open / inside / toggled), plus the
  fp32 `img_emb` copy in features.pt (≤ 0.45 GB). ~15 GB total (README.md §Storage).

## 3. Monitor, failures, outputs

```bash
squeue -u "$USER" -o "%.10i %.30j %.8T %.10M %R" | grep spatial
sacct -j <JOBID> -o JobID,JobName,State,ExitCode,Elapsed,MaxRSS,NodeList
tail -f runs/slurm-spatial-<enc>-<ds>-<JOBID>.log        # STAGE smoke / extract_spatial, "images N/M x img/s"
ls features/*/chunks | wc -l; ls features/*/DONE.json
```

| exit | meaning |
|---|---|
| 2 | bad argument/path, or RUN_DIR exists |
| 3 | smoke failed (see `runs/<JOBID>_<enc>_<ds>/smoke/smoke_FAILED.json`; e.g. CUDA OOM → resubmit with `--export=ALL,BATCH=16`) |
| 4 | features incomplete after extraction |

- **Preemption** (kill-shared): `--requeue` restarts the job in `runs/<JOBID>_<enc>_<ds>_restart<N>/`; chunks whose
  `chunks/chunk_NNNN.json` marker exists are skipped, the rest are recomputed into the same memmaps.
- **Timeout**: not requeued by Slurm; run `bash submit_all.sh --submit` again (resubmits only dirs without
  DONE.json). A job on a dir with DONE.json exits 0 immediately.
- **Concurrency guard**: the extractor holds an exclusive `flock` on `<feature dir>/.lock` (Lustre is mounted with
  `flock`); a second job on the same dir exits with "locked by another running extraction".
- **Illegal instruction** on a node without AVX2 (seen once in v1 on CPU, not reproduced): resubmit.
- Outputs: `features/<encoder-tag>_<samples-sha16>/` (format in README.md):
  `siglip-base-p16-384_{9fef69e4b599e892,c35f132610185082,6ef453ca33781003}` and
  `siglip-so400m-p14-384_{…same…}` for open_hard / inside_v2 / toggled_v1. Per job: `runs/<JOBID>_<enc>_<ds>/`
  with frozen `code/` (+`code.sha256`; python runs from this copy), `run_args.txt`, `versions.txt`, `git_rev.txt`,
  `samples.sha256`, `sif_stat.txt`, `slurm_env.txt`, `nvidia-smi.txt`, `logs/nvidia-smi-monitor.csv`,
  `smoke/smoke_passed.json`, `logs/extract_spatial.log`, `features_DONE.json`.

## 4. Verified on CPU vs GPU-only

Full log: `CPU_VERIFY.log` (from `cpu_verify.sh`, 2026-11-30 20:29–22:27, cn-03-33-01: Xeon E5-2680 v2, **no AVX2**, load ~25 on 12
cores from other agents, so CPU timings are slow). Run dirs: `runs/cpu_verify_20261130-202939/`. Earlier plumbing
attempts are kept in `runs/_debug/` (NOTE.txt). No `Illegal instruction` occurred.

**Verified on CPU** (same SIF + overlay, offline, real checkpoints, the exact `spatial_pipeline.sh` path, SUBSET=40
stratified over split × label; inside_v2 gave 36 rows incl. label −1)

| # | check | result |
|---|---|---|
| 1 | so400m pinned download (rev 9fdffc58), upstream LFS sha256 matched for model.safetensors + spiece.model, sha256 of all files in `encoders/so400m/ENCODER.json` | `encoders/DOWNLOAD_so400m.log`, `MAKE_ENCODER_JSON_so400m.log` |
| 2 | so400m offline load (`encoder/load_check.py` reused read-only, HF cache = `experiments/spatial/hf_cache`, HF_HUB_OFFLINE=1): 878M params (vision 428M), D=1152, finite | `encoders/LOAD_CHECK_so400m.log` (4.2 s/img batch 8, 4.1 GB RSS) |
| 3 | 6/6 (encoder × dataset) runs: smoke PASSED (strict determinism, no warnings) → extract → DONE.json, exit 0 | stages B_*, S_* |
| 4 | pooled from the single vision forward == `get_image_features`: max\|diff\| **0.0**; forwards bitwise repeatable on CPU | smoke records |
| 5 | grids: shapes (N,4,D)/(N,16,D); base mean over 2×2 cells = mean over 4×4 = token mean (≤ 6e-6); fp16 cast finite, max rel. err 3e-4; absmax base ≤ 34, so400m ≤ 57 (far below fp16 max) | smoke + absmax lines |
| 6 | **parity with the v1/v2 GPU features** (base, same sample_ids): max\|diff\| 9.4e-6 / 1.6e-5 / 1.8e-5 (open/inside/toggled; \|x\| ≤ 8), min cosine ≥ 0.9999998; text embeddings max\|diff\| ≤ 4e-6, same queries | stage P |
| 7 | `load_spatial(verify=True)` sha256 of every file OK; `global.npy` == `features.pt:img_emb`; row order = table order; `concat_inputs` dims 3840/13056 (base), 5760/19584 (so400m); `train.zero_shot(feat)` runs: pair finite only for OPEN (v1 definition), sigmoid finite everywhere | stage P |
| 8 | counterpart_ext templates: "is closed" / "is not inside" / "is turned off" | stage P |
| 9 | **resume**: marker of chunk 1 moved away and two of its rows zeroed → re-run `todo=1`, only chunk 0001 recomputed; grids bitwise equal to the original, global max\|diff\| 9.5e-7 (batch composition), text bitwise, `resumed=True` | stage R |
| 10 | re-run on a complete dir → "nothing to do", exit 0 | stage N |
| 11 | head determinism on CPU: linear on [global, grid-flattened] and 1-layer attention over cells, seeded AdamW step bitwise repeatable, grads finite (grid 2 and 4) | smoke records |
| 12 | so400m batch-32 forward on CPU fp32: 285 s, peak RSS 3.72 GiB | stage M |
| 13 | `spatial.sbatch` path (fake SLURM_JOB_ID, fake nvidia-smi): run-dir naming, unset binds, full-data FEATURE_DIR = `features/siglip-base-p16-384_6ef453ca33781003`, smoke aborts on missing CUDA → exit 3 | `runs/_debug/sbatch_path_test.log` |
| 14 | `submit_all.sh` dry run prints the six commands of §1 | |

**Only verifiable on the GPU**
- CUDA path: `--nv`, strict determinism under CUDA (the extraction ops are forward-only: matmul, softmax,
  layernorm, adaptive_avg_pool2d forward; the smoke also runs the two head backward passes; fallback to warn is automatic).
- Actual throughput (base expected 58.7 img/s from v1/v2 jobs; so400m ~10 img/s is an **estimate**) and GPU
  memory (so400m batch 32 ~7 GiB is an **estimate**; the smoke measures it before extracting).
- Bitwise identity of GPU features across preemption/resume (CPU: grids bitwise, pooled ≤ 1e-6).
- Slurm behaviour: `--requeue` restart dirs, `--time` limits on kill-shared, module loading on the compute node.
- Full-size memmaps (3–5 GB) on Lustre and the end-of-job sha256 pass (~1 min estimated).
