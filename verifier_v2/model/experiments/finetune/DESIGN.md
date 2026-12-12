# finetune: does fine-tuning the SigLIP vision tower beat the frozen encoder + head? — DESIGN (pre-registration)

Written 2026-12-01, BEFORE any fine-tuning or any new baseline number exists for this experiment. Only data counts (rows per task,
scene, fold sizes below) were read to fix the folds and the row subset; no label rate, logit or score was used for any choice here.
Binding, unchanged: `../PROTOCOL_V3.md` (+ 2026-12-01 addendum), `../open_v2_loto/DESIGN.md` (data rules), `../v3_joint/DESIGN.md`.
Owner: this folder only. Nothing outside `finetune/` is edited; `v3_joint/loto_v3.py` and `model/{common,train}.py` are imported read-only.
**This experiment is prepared, not run.** Status of every claim below: *design/estimate* until a log says otherwise.

## Question
With the oracle crops, labels and rows of `train_sets/open_v2` held fixed, does adapting the top of the SigLIP vision tower improve
cross-task transfer of OPEN over the frozen-encoder head (the v3_joint winner), measured by task-grouped cross-validation?
It is a **capacity/adaptation** question, not a new predicate, vocabulary or scope; it adds no held-out evaluation.

## Data (fixed)
- Table `train_sets/open_v2/samples.parquet` (+`samples_extra.parquet`), features `868c803f10b2c2c1` (sha-checked by `loto_v3.load_data`).
  Same crops (`sim_projected` oracle boxes, camera `head`), same labels, same rows rule as `open_v2_loto`:
  pool = split in {train, val} of non-held-out tasks; usable = `label != -1` and no `near_occluder`.
  **Held-out tasks 11, 82, 83, 86 and all `test_episode` rows are never read for any choice and never evaluated here.**
  Pool 24 tasks, 248,011 usable rows (3 query texts: cabinet / fridge / microwave).
- **Frame subset (cost control, fixed):** keep every 4th *distinct sampled frame* per (task, episode) (dense rank of `decode_frame`, phase 0,
  ranked over all pool rows so the choice cannot depend on labels or flags), then apply `usable`. Result: **62,037 rows / 40,352 distinct
  frames / 35 videos** (cabinet 34,878, fridge 19,663, microwave 7,496). All rows of a kept frame are kept (several objects per frame).
  Consecutive sampled frames are near-duplicates, so this thins redundancy rather than tasks or objects. Training AND evaluation of the
  fine-tuned model use only these rows. The frozen baseline is reported on exactly the same evaluation rows.

## Folds: 4-fold task-grouped CV (instead of 24-fold LOTO, because one fit is a GPU job, not a CPU head)
Tasks never split across folds (episodes are nested in tasks, so no episode leakage either). Rule, deterministic, from scene and usable-row count only:
order the 24 pool tasks by scene (single floor, double floor lower, restaurant), then by descending usable rows, then task id; fold = snake order
0,1,2,3,3,2,1,0,0,… over that list (`ftlib.assign_folds`). `plan/folds.json` is written by `ft.py plan` and checked on every later command.

| fold | tasks (scene mix) | subset test rows |
|---|---|---|
| 0 | 49, 70 (double); 45, 50, 62 (single); 95 (restaurant) | 15,717 |
| 1 | 2, 8 (double); 24, 64, 67 (single); 91 (restaurant) | 16,629 |
| 2 | 3, 25 (double); 46, 47, 48 (single); 72 (restaurant) | 16,307 |
| 3 | 40, 51 (double); 12, 17, 41, 43 (single) | 13,384 |

Each fold trains on the other 18 tasks (45.4k–48.7k subset rows) and tests on its 6. As in `open_v2_loto`, every test task shares its scene with
training tasks, so this measures new-task-in-seen-scene transfer, not new-scene transfer (state this when reporting). Training on 18 instead of 23 tasks
makes every number here lower than the `open_v2_loto` numbers: **the two experiments are not comparable except through the shared frozen baseline below.**

## What is trained (all configurations, fixed now)
- **Model = the same input-A head on a partly unfrozen image tower.** `x = [i, t, i*t]`, `i` = L2-normalised image embedding
  (`get_image_features`: attention-pooled, as the cached features), `t` = L2-normalised frozen text embedding of the row's query (from `features.pt`,
  3 texts; the text tower is not loaded). Head = `Linear(2304,256)-ReLU-Dropout(0.5)-Linear(256,1)` = the v3_joint winner `A_mlp256_do0.5_wd0.01`.
- **Unfrozen (method = last-N blocks; LoRA rejected):** the last **N = 4** of 12 encoder layers + `post_layernorm` + the attention-pooling head (35.4M of 93.2M
  vision-tower parameters, counted in the CPU smoke). Patch embedding, position embedding and layers 0–7 are frozen and run under `no_grad`. LoRA was rejected because (a) `peft` is not in the
  verified container (`import peft` fails; adding a package would change the verified environment) and (b) LoRA on early layers needs backward through all 12
  layers (~1.9× the cost per step) whereas last-N needs it through 4. N is not searched (cost, and N = 8 would raise activation memory to ~11–12 GB at batch 32).
- **Head initialisation (LP-FT):** the head starts from the frozen baseline head fitted on the *same fold's training rows* (`baseline` stage, "b1" below), then is trained
  jointly with the tower at a smaller LR. Reason: a randomly initialised head sends large gradients into the tower and is the standard way pretrained features
  lose out-of-distribution robustness (linear-probe-then-fine-tune); here OOD (new task) is exactly the quantity measured.
- **No augmentation**, the same crop → 384×384 bicubic resize → (x−0.5)/0.5 as the frozen features (the inputs are identical to the baseline's; checked in the smoke:
  cached uint8 crops reproduce `SiglipImageProcessor` output bit-for-bit, and the untouched model reproduces the cached embeddings).
- Loss: class-weighted BCE, `pos_weight = n_neg/n_pos` of the fold's training subset (as the baseline). AdamW (foreach/fused off), weight decay 0.01 on both groups,
  batch 32, 100 linear warm-up steps then constant LR, grad-norm clip 1.0, fp16 autocast with fp32 master weights + GradScaler, seed 0.
  Eager attention (as the extraction). Epoch = one pass over the fold's training subset (~1,420–1,520 steps).
- **Complete candidate list (2 configs × epochs 1, 2, 3 read off the same run = 6 candidates; epoch 0 = untouched model is a control, not selectable):**

| id | unfrozen | backbone LR | head LR |
|---|---|---|---|
| `last4_lr1e-5` | last 4 blocks + post-LN + pool head | 1e-5 | 1e-4 |
| `last4_lr3e-5` | same | 3e-5 | 1e-4 |

  Nothing is added after a result is seen. If the winner sits at the edge (lr 3e-5, epoch 3) that is reported and a wider grid needs a new DESIGN before it runs.

## Baselines under the same folds and rows (computed by `ft.py baseline`, CPU, using `loto_v3.fit_predict` unedited, 3 threads, strict determinism)
- **b2 = the frozen v3_joint winner `A_mlp256_do0.5_wd0.01_ep20` trained on ALL usable training rows of the fold's 18 tasks** (what the team would deploy; 148k–186k rows),
  scored on the subset test rows. **This is the primary baseline.**
- **b1 = the same head trained on the same subset training rows the fine-tune sees.** It isolates "fine-tune the tower" from "different data amount" and is the LP-FT head init.
- Also (same folds, same rows, from `loto_v3`-style code): normalised elapsed time (`evaluate.fit_binned` on other-fold target rows), majority = 0.5 by construction.
- Both frozen fits are also scored on all usable test rows of the fold (report-only context; the fine-tune is not evaluated there).

## Metric and selection (CV only)
- Per model, one threshold = argmax balanced accuracy on the **pooled OOF logits of all 24 tasks (subset rows)** (`common.best_threshold`), applied to every fold.
  **Primary score = mean over the 24 tasks of per-task balanced accuracy** (the unit of `open_v2_loto`); secondary: mean fold (4) balanced accuracy, mean per-task AUROC.
- Selection among the 6 candidates: highest primary score; ties within 0.005 → higher mean AUROC (0.005) → fewer epochs → lower LR. Selection by CV only; the held-out tasks
  and the elapsed-time/b1/b2 numbers are not used to choose. (Choosing epoch/config on the same CV that is then reported is optimistically biased by a handful of
  candidates; the report states the number of candidates and shows all six.)
- **Decision rules, fixed now:**
  1. *Fine-tune beats frozen* only if the selected candidate's primary score exceeds **b2** by ≥ **0.02** AND it is ahead of b2 in ≥ **3 of 4** folds AND the 95 % task-cluster
     bootstrap CI (24 tasks resampled, 10,000 draws, seed 0) of the paired per-task difference to b2 excludes 0. The 0.02 margin is a judgement made before any result, not derived from data.
     Otherwise the verdict is "no demonstrated benefit". Same table vs b1 is reported as the matched-data effect.
  2. *Visually verified* (PROTOCOL_V3, not re-defined): selected model beats normalised elapsed time by ≥ 0.05 in mean per-task balanced accuracy AND is ahead of it in ≥ 20 of 24 tasks
     (the `open_v2_loto` unit) AND in 4 of 4 folds (ceil(0.8×4)); both must hold. Computed for b1, b2 and the selected fine-tune.
  3. *Precision control:* the epoch-0 (untouched tower, fp16 autocast) score must be within 0.01 of b1's. If not, fp16 autocast distorts the model and no fine-tune result may be
     interpreted until the run is repeated with `AMP=off` (≈ 2× time).
- Reported unconditionally: the 24 per-task rows for every candidate, the epoch-0 control, training-loss curves, n steps, wall time, peak GPU memory.

## Cost estimates (design; the CUDA smoke records the measured numbers)
Reference measurement (verified, `runs/slurm-verifier-v2-open-15697612.log`): **55.2 img/s** frozen forward, fp32, eager, batch 64, this GPU class, 389,898 crops in 7,064 s, 3.9 GB GPU memory.
- GPU memory (batch 32, fp16 autocast, 4 trainable blocks): weights fp32 vision tower 0.37 GB + grads 0.14 + AdamW 0.28 + saved activations of 4 blocks ≈ 4 × 45 MB × 32 ≈ 5.8 GB
  (eager attention keeps the fp32 softmax output, 24 MB/sample/layer, as the largest item) + transient frozen-prefix/attention buffers ≈ 1.3 GB + CUDA context ≈ 0.4 GB ⇒
  **≈ 8 GB allocated, ≈ 9–10 GB reserved of 16 GB**. Batch 64 would be ≈ 15 GB: not used. Eval at batch 64 under `no_grad`: ≈ 3 GB. The smoke aborts if reserved > 14 GiB; fallback `BATCH=16`
  (same effective lr, noted as a deviation).
- Throughput: train step ≈ 191 GFLOP/img vs 115 GFLOP/img forward ⇒ fp32 ≈ 33 img/s (measured-scaled); fp16 tensor cores on this GPU ≈ 1.5–3× ⇒ 50–100 img/s (**unmeasured assumption**).
  Eval forward: 55 img/s fp32 (measured) up to ≈ 165 img/s fp16.
- Per (config, fold): 3 epochs × ≈ 46.5k = ≈ 139k image-steps ⇒ 23–70 min, plus 4 eval passes (epochs 0–3) × ≈ 15.5k = 62k images ⇒ 6–19 min ⇒ **≈ 0.5–1.5 h**.
  Whole experiment = 8 (config, fold) runs ⇒ **≈ 4–12 GPU-hours**; the sbatch asks 4 h per run (2.7× the pessimistic case; resumable, `--requeue`).
- Crop cache (one-off, CPU, 8 workers): 40,352 frames decoded once, 62,037 crops × 442 KB = **27.4 GB** uint8 (`cache/`), estimated 15–40 min (measured in CPU_VERIFY on a tiny subset only).
- Baseline stage (CPU, 6 threads/fold array of 4): b1 ≈ 6–10 min, b2 ≈ 20–35 min per fold (scaled from `open_v2_loto/DESIGN.md`: 600 s for 80k rows at 3 threads), 32 GB RAM each.

## Resumability, provenance, no-overwrite
Stable output paths `runs/main/<config>/fold<k>/` (not per job id): checkpoint every 400 steps and at each epoch end (atomic rename), per-epoch logits files, `DONE.json` last.
A requeue or resubmit continues; a finished run is skipped; `definition.json` (config, subset hash, code sha) must match or the run refuses. Resume restores the optimiser, scaler and CPU/CUDA RNG, and the loader draws its worker seeds from a private generator: on CPU a resumed run equals an uninterrupted
one bit for bit (verified, `CPU_VERIFY.log` step 6); on GPU it is only as exact as the (non-deterministic) CUDA kernels, so `DONE.json` records `resumed_at_least_once`. fp16 GPU training is not bitwise reproducible (non-deterministic kernels only warned, `CUBLAS_WORKSPACE_CONFIG` set); the plan, folds and baseline (CPU, 3 threads) are.
Code is snapshotted to `runs/main/code/<sha12>/` and run from there. Existing results are never overwritten.

## Not decided / out of scope here
- Any held-out (tasks 11, 82, 83, 86) evaluation, a refit on all 24 tasks, or entering M2. If rule 1 says the fine-tune helps, whether to refit and spend a held-out evaluation is the owner's decision.
- Other predicates (INSIDE, TOGGLED_ON), `open_v2_truth` labels, spatial features, detector crops, so400m: not touched.
- More seeds / more folds / N ≠ 4 / LoRA: only via a new DESIGN. One seed means fold-to-fold noise is not separated from seed noise; the bootstrap CI covers task sampling only.
