# v2 protocol: leave-one-task-out model selection (fixed BEFORE any v2 result)

Written 2026-11-30 19:15 UTC, after v1 (job 15683654) results were seen. v1 stays the primary pre-registered result.
v2 is a follow-up, and every report of it must say it was designed after v1's held-out numbers were known.

## Why
v1 selected epochs and checkpoints on `val` = new episodes of the SAME tasks. Selection therefore rewarded memorising
those kitchens: familiar-task test .975, held-out task .505, zero-shot SigLIP .652. v2 selects on tasks the model
has not seen, which is what the research question asks about.

## Data
- Features: cached v1 features `model/features/9fef69e4b599e892/` (OPEN, `train_sets/open_hard`). INSIDE features
  are added when extracted (`data_relational/samples.parquet`), with the same rules.
- Training filter as in v1: `label != -1` and no `near_occluder` flag.
- **Selection pool:** rows with split ∈ {train, val} from the non-held-out tasks only.
- **Never used for any choice:** `test_episode` and `test_heldout_task`. They are evaluated exactly once, at the end.

## Folds
Leave-one-task-out over the tasks in the selection pool (OPEN: 5 tasks). For each fold, fit on the other tasks and
predict the left-out task. This gives out-of-fold (OOF) predictions for every pool row.

## Configurations (complete list; nothing is added after results are seen)
- Input: (A) [img, txt, img⊙txt] as in v1; (B) image only (valid for single-predicate OPEN only);
  (C) A + the zero-shot SigLIP logit for the query and its "closed" counterpart.
- Head: linear; MLP with hidden 64 or 256, dropout 0.2 or 0.5.
- Weight decay 1e-4 or 1e-2. A fixed number of epochs, 5 or 20 (no early stopping). AdamW lr 1e-3, batch 256,
  class-weighted BCE, seed 0.
- Total: 3 inputs × (linear 2×2 + MLP 2×2×2×2) = 60 configs × 5 folds.

## Selection rule
- **Primary:** mean over folds of balanced accuracy on the left-out task, using one global threshold. The threshold
  is chosen to maximise balanced accuracy on the pooled OOF predictions of that config.
- **Tie-break (within 0.005):** mean fold AUROC, then the simpler model (linear < MLP-64 < MLP-256, fewer epochs).
- **Baselines under the same LOTO protocol:** zero-shot SigLIP with a LOTO-calibrated threshold; normalized elapsed
  time.

## Final evaluation (once)
Refit the selected config on the whole selection pool, apply the pooled-OOF threshold, then evaluate `test_episode`
and `test_heldout_task` with the v1 evaluation slices (`all_labeled`, `target`, `same_model_heldout`, `clean`,
`crop_clipped`, `hard_near_threshold`). Report v1 and v2 side by side with this caveat.
