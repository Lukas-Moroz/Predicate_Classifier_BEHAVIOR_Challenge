# verifier_v2/model: how to submit the GPU job

All code was prepared and run end to end on CPU on the dev node (cn-03-33-02, which has no GPU and no Slurm). See §5.
The GPU job runs the same `run_pipeline.sh` with `DEVICE=cuda` and no subset.

## 1. Recommended: extract on the GPU, train on the CPU here

Head training is cheap, so only feature extraction needs the GPU.

**Step 1: from a KOA login shell**

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
squeue -u "$USER" -n verifier-v2-open        # check that nothing of ours is already queued
ls -la ../data/samples.parquet                # final multi-task OPEN table, 94,753 rows
sbatch train.sbatch extract                   # equivalent to: sbatch train.sbatch extract ../data/samples.parquet
```

**Step 2: back on the dev node, once `features/<tag>/DONE.json` exists**

Train the heads and evaluate on the CPU. No sbatch is needed.

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
RUN_DIR=$PWD/runs/cpu_train_$(date +%Y%m%d-%H%M%S) DEVICE=cpu THREADS=12 \
    SAMPLES=$PWD/../data/samples.parquet bash run_pipeline.sh train
```

The CPU training run is estimated at 15–40 min: ≤60 epochs × 2 heads on about 70k training rows, plus a 1000-resample
bootstrap. Results go to `runs/cpu_train_*/eval/metrics.md`.

## 2. Alternative: two chained GPU jobs, or one job

Note: `../chain/chain.sbatch` (by the lead) wraps `run_pipeline.sh MODE` with the same `RUN_DIR`/`SAMPLES`/`DEVICE`
env interface.

```bash
j1=$(sbatch --parsable train.sbatch extract ../data/samples.parquet)
sbatch --dependency=afterok:${j1%%;*} train.sbatch train ../data/samples.parquet
# or a single job that does both:
sbatch train.sbatch all ../data/samples.parquet
```

**Fallback dataset:** use this only if `../data/samples.parquet` is unusable. It covers pilot task 0008 only and has
no held-out task.

```bash
sbatch train.sbatch all /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/dev_samples.parquet
```

**Safety valves:** these thin the extraction if time is short. The selection is part of the feature tag, so it
gets its own feature dir. Pass the same `EXTRACT_ARGS` to the later `train` run so it finds that dir.

```bash
sbatch --export=ALL,EXTRACT_ARGS="--stride 2" train.sbatch extract          # every 2nd sampled frame per episode
sbatch --export=ALL,EXTRACT_ARGS="--max-per-split 20000" train.sbatch extract
```

## 3. Monitor

```bash
squeue -u "$USER" -n verifier-v2-open
sacct -j <JOBID> -o JobID,JobName,State,ExitCode,Elapsed,MaxRSS,NodeList
tail -f runs/slurm-verifier-v2-open-<JOBID>.log     # stage banners: STAGE smoke / extract_features / train / evaluate
ls features/*/chunks | wc -l; ls features/*/DONE.json
```

| Exit code | Meaning |
|---|---|
| 2 | Bad argument or path, or RUN_DIR already exists |
| 3 | Smoke test failed. The job aborts before doing any work; see `runs/<JOBID>_<mode>/smoke*/smoke_FAILED.json` |
| 4 | Features are incomplete or missing |

**Preemption or timeout:** `#SBATCH --requeue` restarts the job in `runs/<JOBID>_<mode>_restart<N>/`. Finished
chunks in `features/<tag>/chunks/` are skipped. You can also resubmit `sbatch train.sbatch extract` by hand; it
resumes the same way. Running extract against a dir that already has `DONE.json` does nothing.

## 4. Where outputs land

**Stable feature dir: `features/<samples-sha16>[_selection]/`**

This dir is the same for every job that uses the same samples and selection. The dir for the final data is
`features/5f29bf01025100…/` (the first 16 hex of its sha256).

| path | content |
|---|---|
| `manifest.json` | selection, data sha256, sample-id-list sha256, unit/chunk definition, encoder id. A resume with a different definition is refused |
| `chunks/chunk_NNNN.pt` | image embeddings for one chunk, written atomically |
| `features.pt` + `features.json` | all rows: image and text embeddings, counterpart texts, logit scale/bias, encoder identity, data sha, runtime, timing |
| `DONE.json` | written last |

**Per-job dir: `runs/<JOBID>_<mode>/`** (or `runs/cpu_*` for CPU runs)

| path | content |
|---|---|
| `code/` + `code.sha256` | **frozen copies of every .py, config.json, run_pipeline.sh, train.sbatch, ENCODER.json, env.sh, taken at job start. Python runs from this copy**, so edits between chained jobs cannot change a running job |
| `run_args.txt`, `git_rev.txt`, `samples.sha256`, `sif_stat.txt`, `slurm_env.txt`, `apptainer_version.txt`, `versions.txt` (torch/transformers/… + `pip list`) | provenance |
| `nvidia-smi.txt`, `logs/nvidia-smi-monitor.csv` | GPU identity and a utilisation log every 30 s |
| `smoke/smoke_passed.json` (extract) / `smoke_heads/smoke_passed.json` (train) | smoke records |
| `train/{linear,mlp}.pt` | best checkpoints: state_dict, optimizer, config, feature-file sha256, data sha256, encoder id |
| `train/predictions.parquet`, `thresholds.json`, `train_summary.json`, `*_curves.csv` | scores for every row (including label −1), thresholds, training curves |
| `eval/metrics.json`, `eval/metrics.md` | final tables (§6) |
| `logs/*.log` | per-stage logs |

## 5. What was verified on CPU and what can only be verified on the GPU

The full log is `CPU_VERIFY.log`, produced by `cpu_verify.sh`. The outputs are in `runs/cpu_verify_20261130-050242/`.
Failed or aborted earlier attempts are preserved in `runs/_aborted/`, each with a NOTE or log.

**Verified on CPU (in the same SIF + overlay, offline, with the real SigLIP checkpoint `41aec1c8`)**

| # | Check | Evidence |
|---|---|---|
| 1 | The dev table converts cleanly from the pilot table. Counts match the pilot's visible-clean counts exactly (train 11,979/1,772, val 1,873/350, test 5,207/1,133) | `dev_samples.manifest.json` |
| 2 | Seek-based decode equals the pilot-style sequential decode, with PTS == frame-index asserted, **bitwise**, on 153 frames up to frame 39,785 | `verify_decode.py`; log line "decode check OK" |
| 3 | The schema guard rejects episode-local `frame` values in multi-episode mp4s | synthetic test ("guard ok") |
| 4 | Metric helpers are correct: AUROC 0.75 on a 4-point example, balanced accuracy, F1, threshold sweep | synthetic test |
| 5 | **MODE=all on `dev_samples` (stage A):** encoder+heads smoke PASSED (strict determinism, no warnings) → chunked extract (198 rows, 1 chunk) → heads-only smoke → train → evaluate, all with exit 0 | `runs/cpu_verify_20261130-050242/A_dev_all/` |
| 6 | Running extract again on a complete dir does nothing ("features already complete … nothing to do") | stage A log |
| 7 | Smoke checks on CPU: finite grads, params change, a seeded AdamW step is bitwise repeatable for linear and MLP, checkpoint round trip is identical | `smoke*/smoke_passed.json` |
| 8 | Extracting the same 198 rows twice (different runs) gives the same downstream MLP metrics, so CPU features are reproducible | stage A vs the earlier dry run |
| 9 | Decode workers: forked DataLoader workers with single-threaded FFmpeg run 161 crops/s with 6 workers on the real data (CPU, decode+crop+preprocess only) and 35 crops/s with 0 workers | `bench_decode.py` |
| 10 | Smoke on the **real** `samples.parquet` passed when run by hand (128.7 s) | see the NOTE in CPU_VERIFY.log |
| 11 | **Real `samples.parquet`, stage B (MODE=extract):** 240-row stratified subset covering all 4 splits (including test_heldout_task), 9 videos, 3 chunks. Smoke PASSED, then 240 crops embedded and features.pt + DONE.json written | `runs/cpu_verify_20261130-050242/B_real_extract/`, `features/5f29bf0102510014_sub240/` |
| 12 | **Real data, stage B2 (MODE=train on CPU from the cached features, the recommended path):** heads-only smoke PASSED → train (training filter excluded 11 `near_occluder` rows) → evaluate. Every slice was produced, including `same_model_heldout` (n=27) and `target` on test_heldout_task | `runs/cpu_verify_20261130-050242/B2_real_train/eval/metrics.md` |
| 13 | **Resume (stage C):** moved DONE.json, features.pt and chunk_0001 aside, then re-ran extract. Output showed `todo=1`, only chunk 0001 was recomputed, and the reassembled features carry `resumed=True`. Max abs difference against the original is 2.4e-06 (not bitwise, because batch composition differs); text embeddings are bitwise equal | CPU_VERIFY.log "resume check" |

**Bugs found and fixed during CPU verification**

- **PyAV deadlock:** the Python log callback deadlocked inside FFmpeg frame threading. The fix uses the native log
  callback and single-threaded decode.
- **AF_UNIX socket path too long:** the DataLoader socket path was too long while TMPDIR was under the run dir. TMPDIR
  is now a short `/tmp/vv2_*` dir.
- **Pandas `.flags` name clash:** `df.flags` is the pandas `Flags` attribute, not the column. The code now uses
  `df["flags"]`.
- **Spawn startup:** spawned workers took minutes each to start, so workers are now forked before the encoder loads.

Attempt 2 was **not** a deadlock. I misread a slow seek on the contended node and interrupted it (see its NOTE.txt).

**Not reproduced:** one `Illegal instruction (core dumped)` at the start of stage B's smoke. The same command passed
when re-run by hand. If this happens on the GPU node, simply resubmit.

**Only verifiable on the GPU**

- The CUDA path in general: `--nv`, `torch.cuda`, deterministic cuBLAS with `CUBLAS_WORKSPACE_CONFIG`, and
  `use_deterministic_algorithms(True)` raising on no op in the head backward. The head backward contains only Linear,
  ReLU, Dropout and BCE-with-logits ops, all of which have deterministic CUDA kernels. The CUDA smoke checks this
  first and aborts with exit 3. If it fails on determinism, resubmit with `--export=ALL,DETERMINISM=warn`; the warning
  is logged in `smoke_passed.json`.
- Encoder throughput on the RTX 5000, and whether the run is GPU-bound or decode-bound.
- `pin_memory`, GPU memory use, and the nvidia-smi monitor.
- Slurm behaviour: `--requeue` after kill-shared preemption (the restart dir naming), `afterok` chaining, and module
  loading of apptainer on the compute node.
- Bitwise identity of GPU embeddings across an interrupted and resumed run. Batch composition differs after a resume;
  the result is recorded in `features.pt:resumed_from_existing_chunks`.
- Metrics on the full data. All CPU metrics come from 3 epochs on about 130 labelled rows and are **plumbing only:
  they are not results**.

## 6. What the stages do

**smoke.py**

- **extract mode:** loads SigLIP on DEVICE, takes 8 labelled train crops (both classes) and runs image and text
  forwards. It then checks:
  - the encoder output is finite;
  - two identical encoder forwards match bitwise (recorded only, not fatal);
  - for both heads (linear and MLP), a class-weighted BCE backward plus AdamW step under
    `torch.use_deterministic_algorithms(True)` gives finite grads and changes the parameters;
  - a second seeded step is bitwise identical;
  - a checkpoint save and reload gives identical outputs.
- **train mode:** runs the same head checks on cached features, with no encoder.

**extract_features.py**

- Groups rows by video and splits each video's sorted unique frames into units of 512 frames.
- A unit seeks once and then decodes sequentially. It re-seeks only across gaps of more than 64 frames, for example
  between episodes. Every decoded frame's PTS is checked against the exact frame index.
- Decoding runs in 6 forked DataLoader workers, with single-threaded FFmpeg each. The workers crop, then apply
  `SiglipImageProcessor`.
- The main process runs `get_image_features` in fp32.
- Embeddings are saved in chunks of 4 units.

**train.py**

- **Input:** `[i, t, i*t]` with L2-normalised embeddings, fed to a linear head and an MLP (256 hidden, dropout 0.2).
- **Training rows:** label ≠ −1 and no `near_occluder` flag. This is `config.json:train_exclude_flags`, and the same
  filter is used for val early stopping and zero-shot calibration.
- **Loss and optimiser:** class-weighted BCE; AdamW with lr 1e-3 and wd 1e-4 (foreach and fused off); batch 256.
- **Early stopping:** at most 60 epochs, patience 10, on val balanced accuracy at logit 0. The first best epoch wins.
- **Zero-shot baseline:** softmax over {"the X is open", "the X is closed"} using SigLIP's logit scale and bias,
  plus sigmoid(open). Thresholds are calibrated on val.

**evaluate.py**

- **Splits:** val, test_episode, test_heldout_task.
- **Slices:**
  - `all_labeled`
  - `train_filter`
  - `clean` (flags == "")
  - **`target`**: role == target, from `data/samples_extra.parquet`. **This is the main number**, because every
    distractor is closed.
  - **`same_model_heldout`**: test_heldout_task rows for `top_cabinet_lkxmne_{0,1,2}`. This is the cleanest
    perception test.
  - `crop_clipped`
- **Breakdowns:** per task and per object_category within each slice.
- **Metrics:** balanced accuracy, AUROC, precision, recall, F1 and the confusion matrix, with episode-level
  bootstrap 95% CIs.
- **Baselines:** majority, elapsed time, normalised elapsed time, and phase-name lookup. They are fit on train
  target rows using only `t_seconds`/`phase_name`, then applied to every row. They cannot tell objects in the same
  frame apart. The phase lookup falls back to the train prior for unseen phase names, and the report gives phase
  coverage for each split.

**Container:** `/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif` with the `../encoder/env.sh` overlay (transformers
4.53.2, huggingface_hub 0.34.4, tokenizers 0.21.1, sentencepiece 0.2.0), run with `--cleanenv` (and `--nv` on GPU).
It sets `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` and `CUBLAS_WORKSPACE_CONFIG=:4096:8`, and turns TF32 off. The
scratch tree is bound read-only; only the run dir and `features/` are writable. The job needs no network access.

## 7. Resource request and walltime estimate

Request: 1× Quadro RTX 5000 16 GiB, 8 CPUs, 32 GB RAM, 3 h, partition kill-shared, `--requeue`.

**Real data**

| Quantity | Value |
|---|---|
| Rows | 94,753 |
| Unique frames | 56,469 |
| Videos | 9 |
| Decoded frame span | about 534k frames |
| Sampling | stride 9 frames, plus every 2nd frame near flips |

**Stage estimates**

| Stage | Estimate | Basis |
|---|---|---|
| Smoke | 1–3 min | Includes sha256 of the 0.8 GB checkpoint and the model load. Measured 2–4 min on the contended CPU node |
| Decode + preprocess | ≈ 10 min if not overlapped | Measured 161 crops/s with 6 workers on CPU, so about 590 s for 94,753 crops. It runs in parallel with the encoder |
| SigLIP-B/16-384 fp32 encode | ≈ 25–40 min | About 105 GFLOP per image. RTX 5000 fp32 peak is about 11 TFLOP/s, giving a ceiling near 100 img/s; I assume 40–70 img/s in practice. **Not measured** |
| **Extract total** | **≈ 30–50 min** | |
| Train on GPU | < 5 min | ≤60 epochs × 2 heads, about 70k training rows, 2304-dim input |
| Train on CPU here | 10–30 min | |
| Evaluate | 5–15 min | 3 splits × 4 bootstrapped slices × 8 methods × 1000 resamples |
| **MODE=all total** | **≈ 45–75 min** | |

**Why 3 h**

- 3 h is more than twice the upper estimate.
- It is short enough to queue quickly on kill-shared.
- If the encoder turns out much slower than assumed, the run will not lose work: chunks persist, and `--requeue` or a
  manual resubmit resumes.
- To finish within the time limit anyway, use `EXTRACT_ARGS="--stride 2"`. That halves the rows and keeps the dense
  flip windows partially.

**Memory**

| Component | Use |
|---|---|
| Model (fp32) | 0.8 GB GPU |
| Activations at batch 64 × 577 tokens with eager attention | ≈ 2–3 GB GPU |
| Host: 6 workers | ≈ 0.4–0.6 GB each |
| Host: features | 0.3 GB |

32 GB leaves wide headroom. The fp16 option (`--fp16-autocast`) exists but is off for reproducibility.

**Disk:** `features/<tag>/` ≈ 0.3 GB of chunks plus 0.3 GB for features.pt.

## 8. Files in model/

| file | role |
|---|---|
| `train.sbatch` | GPU job (`extract`, `train` or `all`, plus an optional SAMPLES path) |
| `run_pipeline.sh` | stage runner for GPU and CPU. Interface: `run_pipeline.sh MODE` with env `RUN_DIR`, `SAMPLES`, `DEVICE`, … |
| `common.py` | schema checks, PTS-checked decode, SigLIP loading, metrics, determinism |
| `smoke.py` | encoder+heads smoke, or heads-only smoke with `--features` |
| `extract_features.py` | chunked, resumable feature extraction into `features/<tag>/` |
| `train.py` | linear and MLP heads plus zero-shot baselines; `config.json` holds the hyperparameters and the training flag filter |
| `evaluate.py` | slices, baselines, bootstrap; writes `metrics.json` and `metrics.md` |
| `build_dev_samples.py` → `dev_samples.parquet` (+ `.manifest.json`) | fallback dataset converted from the pilot table (read-only) |
| `cpu_verify.sh` → `CPU_VERIFY.log` | CPU verification suite (`STAGES="A B B2 C D"`) |
| `verify_decode.py`, `bench_decode.py` | decode equality check and decode throughput benchmark |
| `runs/_aborted/` | preserved failed or aborted attempts, each with a NOTE |
