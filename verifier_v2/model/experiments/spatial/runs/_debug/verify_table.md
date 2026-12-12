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
