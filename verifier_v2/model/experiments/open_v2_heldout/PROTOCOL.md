# open_v2 held-out evaluation (one time) — PROTOCOL

Written 2026-12-02, BEFORE any held-out number was computed. Approved by the owner ("push to do all the tasks"). No
held-out label has been read to write this file; only split / task / scene columns were listed.

## Model (frozen, fixed)
- Selected config of `open_v2_loto` (selection.json): `C_mlp256_do0.5_wd0.01_ep20` (input C = [img, txt, img*txt] +
  2 zero-shot logits; MLP 256, dropout 0.5, wd 0.01, 20 epochs, lr 1e-3, batch 256, seed 0).
- Refit ONCE on all non-held-out pool rows: `pool & usable` of `train_sets/open_v2` (split train/val, task not held out;
  usable = label >= 0 and no `near_occluder` / `not_visible` flag), features `model/features/868c803f10b2c2c1`, with
  `v3_joint/loto_v3.fit_predict` (identical recipe to the LOTO fits). Code asserts no held-out / test_episode row is in
  the training set. The fitted head is saved before the held-out step runs (`fit` subcommand).

## Thresholds (fixed before scoring)
- PRIMARY: the pooled-OOF threshold from open_v2_loto selection: **open = -1.0298852920532227 logit**.
- SECONDARY (strict alternative): median over the 24 LOTO folds of the threshold chosen on the other 23 folds' OOF logits
  (same `best_threshold` rule); computed in `fit` from stored OOF only and written to `fit/thresholds.json`.
- AUROC is threshold-free and is reported for every slice.

## Baseline
- Elapsed-time (normalized) lookup fitted on pool target rows (`evaluate.fit_binned`, as in loto_v3 final), threshold =
  its pooled LOTO threshold from selection.json (0.5373558118899734); strict alternative = median of per-fold thresholds.

## Held-out data and reporting
- `test_heldout_task` of open_v2: task 11 (putting_dishes_away_after_cleaning, house_single_floor, 8 episodes) and tasks
  82 store_batteries, 83 store_honey, 86 make_gift_bags_for_baby_showers (scene Rs_int, 6 episodes each).
- Task 11 was seen before in earlier v1/v2 OPEN final evaluations -> reported SEPARATELY, labelled "not clean".
- Tasks 82/83/86: scene Rs_int never appears in the pool (pool scenes: house_single_floor, house_double_floor_lower,
  restaurant_diner) -> reported as **new-scene transfer**, the headline.
- `test_episode` split (held-out episodes of pool tasks) is reported as a secondary, within-task check.
- Rows scored: `usable` rows (same filter as training). Also reported: all labelled rows (label >= 0) without the flag filter.
- Per task and pooled over the new-scene tasks: balanced accuracy (primary threshold and strict), AUROC, precision, recall,
  confusion, episode-level bootstrap 95% CI (B = 1000, `evaluate.bootstrap`), and the elapsed-time baseline.

## Pre-registered decision ("visually verified" on held-out, new-scene tasks 82/83/86)
- Mean over the 3 tasks of balanced accuracy at the PRIMARY threshold minus the elapsed baseline (its primary threshold)
  >= 0.05, AND the model is ahead of elapsed on >= ceil(0.8 x 3) = 3 of 3 tasks.
- Reported also with the strict thresholds (secondary). Task 11 and test_episode do not enter the verdict.

## One-time guard
- `eval_heldout.py final` refuses to run without `--i-confirm-heldout`, refuses if `final/STARTED` exists, and writes
  `final/STARTED` before reading any held-out label. Results: `final/metrics.json`, `final/metrics.md`,
  `final/predictions.parquet`.

## Pre-run notes (2026-12-02, before any held-out scoring)
- `fit` done (fit/head.pt; 248,011 pool rows, 358 s). Pooled threshold reproduced from OOF (assert). The strict median of
  the 24 per-fold thresholds equals the pooled value (-1.0299; per-fold range -1.458..-0.640), so primary and strict
  thresholds coincide for the model; elapsed: 0.5374 both (per-fold values 0.5374 / 0.5443).
- `verify-pool` (verify/verify_pool.md) is an IN-SAMPLE plumbing check on pool tasks 2/25/64 through the final code path;
  its numbers (~0.99) are training-set fits, NOT results.
- Guards checked: `final` without --i-confirm-heldout refuses before loading data; `fit` refuses a second refit.
