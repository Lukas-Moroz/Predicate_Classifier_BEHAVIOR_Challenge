# finetune_v2 — DESIGN (pre-registration)

Written 2026-12-02, BEFORE any fine-tuning on open_hard and before any refit. Only data counts (rows, tasks, frames, videos per task) were read
for open_hard. Binding, unchanged: `../PROTOCOL_V3.md`, `../finetune/DESIGN.md` (recipe, rules), `../v3_joint/DESIGN.md` (OPEN folds and data rules).
Owner: this folder only. `finetune/` is read-only (its plan, crop cache, CV results and the code snapshot `finetune/runs/main/code/6fb65ec2b2bb`).
Context (not a result of this experiment): `finetune/` passed its rule 1 on open_v2 (strict mean task bacc 0.905 vs frozen b2 0.869);
on open_hard every frozen LOTO model fails the strict "visually verified" rule (strict bacc 0.634–0.679, `../strict_threshold/RESULTS.md`).

## A. Fine-tune on open_hard — does adapting the tower fix the hard OPEN set?

**Question.** With open_hard's oracle crops, labels and rows fixed, does the `finetune/` winner recipe beat the frozen v3_joint winner under
leave-one-task-out, scored with strict thresholds?

- **Data:** `train_sets/open_hard` (+ sidecar), frozen features `9fef69e4b599e892` (the v3_joint OPEN source). Rules as `loto_v3.load_data`: pool =
  train/val split of non-held-out tasks, usable = label ≠ −1 and no excluded flag. Held-out task 11 and all `test_episode` rows are never read for any
  choice and never evaluated. Pool: 5 tasks (2, 8, 25, 67, 70), 55,755 usable rows, 38,405 distinct frames, 7 videos.
- **Frame subset:** none (stride 1). open_hard is already the hard near-transition subset; thinning it would discard exactly the frames in question.
  Cost is affordable (below). This differs from `finetune/` (stride 4), stated here.
- **Folds:** leave-one-task-out = the v3_joint OPEN folds: fold k = k-th pool task in ascending id (2, 8, 25, 67, 70). Each fold trains on 4 tasks.
- **Model and training (fixed, = the `finetune/` selected recipe):** last 4 of 12 vision blocks + post-LN + pooling head unfrozen; input-A head
  `A_mlp256_do0.5_wd0.01` initialised from the frozen head fitted on the fold's training rows (LP-FT); backbone LR 1e-5, head LR 1e-4, AdamW wd 0.01,
  batch 32, 100-step linear warm-up, grad clip 1.0, fp16 autocast + GradScaler, seed 0, 3 epochs, logits stored at epochs 0–3.
  **Candidates: epochs 1, 2, 3 of the one config (3 candidates); epoch 0 is the precision control.** No other config is added after a result.
- **Baselines (same folds, rows):** b2 = frozen v3_joint winner `A_mlp256_do0.5_wd0.01_ep20` on ALL usable training rows of the fold (primary);
  b1 = the same on the fine-tune's training rows (identical to b2 here because stride = 1; kept for code identity); normalised elapsed time
  (fit on other folds' target rows). Context only, not re-run: the published joint v3_joint OPEN strict result (`../strict_threshold/`).
- **Metric (PRIMARY = strict thresholds):** for fold k the threshold is `common.best_threshold` on the OOF logits of the other 4 folds, applied to the
  left-out task. Primary score = mean over the 5 tasks of balanced accuracy at that threshold; also mean task AUROC; pooled-OOF-threshold numbers are
  reported next to it (not primary). Same thresholding for every model, elapsed time included.
- **Selection:** highest primary; ties within 0.005 → higher mean AUROC (0.005) → fewer epochs.
- **Decision rules (as `finetune/DESIGN.md`, adapted to 5 folds):**
  1. Fine-tune beats frozen iff primary − b2 ≥ 0.02 AND ahead of b2 in ≥ 4 of 5 folds (ceil 0.8×5) AND the 95 % task-bootstrap CI (5 tasks, 10,000 draws)
     of the paired difference excludes 0. (With 5 tasks the CI is coarse; stated.)
  2. Visually verified (PROTOCOL_V3): gap to elapsed time ≥ 0.05 AND ahead in ≥ 4 of 5 tasks/folds, strict thresholds.
  3. Precision control: epoch-0 within 0.01 of b1.
- **Code:** copies of `finetune/{ftlib,ft,build_cache}.py`; changes marked `# v2:` — constants (source, 5 LOTO folds, stride 1, one config),
  warm-up-aware smoke (same linear warm-up as training; the `finetune/` in-job 6-step smoke without warm-up tripped on two lr 3e-5 runs), strict-threshold report.
- **Cost (from `finetune/` measurements: 83.7 img/s train, 137 img/s eval, cache 62k crops in 14 min on 8 CPUs):** per fold ≈ 3 × 44.6k = 134k train
  images ≈ 27 min + 4 × ≈ 11.2k eval ≈ 5.5 min + load ≈ **35–45 min**; 5 folds ≈ **3–3.75 GPU-h** (+ smoke 0.2 h). Crop cache ≈ 24.6 GB, ≈ 15 min CPU.
  GPU memory as `finetune/` (batch 32 measured there).

## B. Final refit for the held-out evaluation (prepared; the held-out scoring needs an explicit owner decision)

- **Refit (runs unattended):** the `finetune/` selected candidate (`last4_lr1e-5`, epoch 1) trained once on ALL 62,037 plan rows of the 24 pool tasks
  (`finetune/plan`, stride 4, usable; cached crops `finetune/cache`, both read-only), with the exact code of the CV runs (snapshot
  `6fb65ec2b2bb`, `ft.cmd_train` with fold −1 = no test rows, EPOCHS = 1 ⇒ ≈ 1,940 steps vs ≈ 1,450 in a CV fold). LP-FT head init = frozen head
  fitted on the same 62,037 rows. Output: `refit/runs/last4_lr1e-5/fold-1/ckpt.pt` (final state) + `DONE.json`. Frozen comparator for the
  held-out table: b2all = frozen `A_mlp256_do0.5_wd0.01_ep20` on all usable pool rows (cached features). ≈ 0.3–0.5 GPU-h.
- **Held-out scoring (`refit.py heldout`, `heldout_gpu.sbatch`): refuses unless `--i-confirm-heldout` (and `HELDOUT_CONFIRM=yes`) is given; refuses a
  second run.** Rows: open_v2 `test_heldout_task` rows (tasks 11, 82, 83, 86), usable, every 4th distinct frame per episode (the plan rule).
  Thresholds fixed BEFORE scoring and written to `results/heldout/thresholds_fixed_before_scoring.json`: the pooled-OOF thresholds of the 4-fold CV
  (`finetune/results/main_v2/results.json`) for the fine-tune (ep1), b2 and elapsed time. Known limitation: the refit trains ~1.3× more steps on 24
  instead of 18 tasks, so the CV threshold may be slightly off for it; AUROC (threshold-free) is reported next to balanced accuracy.
  Reports per task bacc/AUROC for fine-tune, b2all, elapsed time; writes `HELDOUT_USED`.
- Held-out tasks 82, 83, 86 are a scene not seen in the pool (see RESUME / memory); report it as new-scene transfer.

## Not in scope
Other predicates, so400m, spatial, detector crops, LoRA, more seeds/configs: only via a new DESIGN.
