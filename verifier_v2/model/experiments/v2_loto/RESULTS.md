# v2 (leave-one-task-out selection): results

**Caveat: v2 was designed after v1's held-out numbers were known (PROTOCOL.md, written 2026-11-30 19:15 UTC).
v1 (job 15683654) stays the primary pre-registered result. v2 is a follow-up.**

## What was done
- Pool: OPEN features (v1 cache `features/9fef69e4b599e892`), splits train+val of the 5 non-held-out tasks,
  `label != -1`, no `near_occluder`: 55,755 rows. Five folds, each leaves out one task.
- All 60 protocol configs × 5 folds were fit (300 OOF predictions, `oof_results.jsonl`, `oof_preds/`). Each config
  gets one threshold, the one that maximises balanced accuracy on its pooled OOF predictions. The score is
  the mean fold balanced accuracy at that threshold.
- **Selected: `B_linear_wd0.0001_ep20`**, a linear head on the image embedding only. Mean LOTO balanced
  accuracy is 0.719 (folds 0.760 / 0.768 / 0.839 / **0.536** / 0.693) and AUROC is 0.837. Threshold: logit −1.482.
  Six configs tied within 0.005 on the primary metric. The AUROC tie-break then left the two B-linear-ep20
  configs, and the higher primary decided between them. Reading the AUROC tie-break exactly instead of with
  the 0.005 tolerance picks the same config.
- The selected config was refit on the whole pool and evaluated once on `test_episode` and `test_heldout_task`,
  using v1's slice and metric code (`evaluate.slice_masks`, `metrics_for`, episode bootstrap with B=1000).

## Results (balanced accuracy [95% CI] / AUROC)
| slice (n) | v1 MLP | v1 linear | **v2** | zero-shot SigLIP (LOTO thr.) | elapsed time, norm. (LOTO) |
|---|---|---|---|---|---|
| familiar-task test, all rows (12241) | 0.975 [0.96–0.99] / 0.997 | 0.929 / 0.982 | 0.794 [0.74–0.84] / 0.969 | 0.666 / 0.745 | 0.605 / 0.689 |
| familiar-task test, target only (7113) | 0.961 / 0.993 | 0.896 / 0.967 | 0.681 [0.60–0.73] / 0.949 | 0.690 / 0.743 | 0.620 / 0.724 |
| held-out task, all rows (23713) | 0.505 / 0.670 | 0.487 / 0.510 | 0.527 [0.50–0.55] / 0.579 | 0.596 / 0.741 | 0.553 / 0.604 |
| held-out task, same-model slice (10334) | 0.510 / 0.806 | 0.502 / 0.745 | **0.605** [0.58–0.63] / 0.752 | 0.538 / 0.825 | 0.579 / 0.669 |
| held-out task, target only (6123) | 0.511 / 0.701 | 0.503 / 0.840 | **0.655** [0.62–0.68] / 0.809 | 0.539 / 0.840 | 0.654 / 0.945 |

Full tables, including CIs, per-task results and the other slices: `final_eval/metrics.md`. The v1 columns
were recomputed from v1's predictions with v1's thresholds, and they match v1's `eval/metrics.md`.

## What it means
- **Verified:** on the held-out task, v2 has higher balanced accuracy than v1 on the target slice
  (0.655 vs 0.511) and on the same-model slice (0.605 vs 0.510). On the familiar-task test it is much
  lower (0.794 vs 0.975 on all rows). Selecting on unseen tasks did trade memorisation for transfer.
- **Verified:** v2 does **not** rank held-out examples better. Its held-out AUROC is at or below that of v1
  linear and of zero-shot SigLIP on the target slice (0.809 vs 0.840 and 0.840). On the same-model slice it is
  below v1 MLP and zero-shot (0.752 vs 0.806 and 0.825).
- **Interpretation:** most of v2's held-out gain therefore comes from a better operating point (threshold),
  not from better perception. v2 still misses most open targets (recall 0.31 on held-out target).
- **Verified:** a non-visual baseline does as well as v2 on held-out targets. Normalised elapsed time
  under the same LOTO protocol gets 0.654 balanced accuracy and 0.945 AUROC. On all held-out rows,
  zero-shot SigLIP beats v2 (0.596 vs 0.527).
- **Verified:** one LOTO fold (task 67, boxing_food_after_dinner) is near chance for every config
  (balanced accuracy 0.50–0.55, AUROC 0.56–0.77). Transfer across tasks is uneven even inside the pool.
- **Verified:** the image-only input (B) ranked best. Adding the query text (A) or the zero-shot logits (C)
  did not help under LOTO, and the top 8 configs are all linear (best MLP: 0.698).
- No v2 number shows a visual verifier that transfers to a new task better than "how far into the episode are we".

## Implementation notes (verified)
- Epoch-5 configs were read off their 20-epoch siblings after epoch 5. The learning rate is constant and
  there is one seeded RNG stream, so this is the same computation. `verify-snapshot` refit three ep5 configs
  from scratch, one per input variant, and matched them bitwise (`logs/verify_snapshot.json`). 143 of 300
  records are such snapshots (`derived_from` field).
- Zero-shot "LOTO thr.": in the folds, the threshold came from the other four tasks (mean fold balanced
  accuracy 0.517). For the final evaluation, the threshold maximises balanced accuracy on the whole pool
  (0.4915 on the pair softmax). v1 used a threshold calibrated on val (0.7217), which gave 0.633 on held-out target.
  The zero-shot balanced-accuracy numbers depend heavily on the threshold.
- Elapsed-time baseline: `evaluate.fit_binned` on pool target rows, with a pooled-OOF threshold (0.7155).
- Reproduce: `bash run.sh run --workers 4 --threads 3` (resumable), then `bash run.sh verify-snapshot --threads 3`,
  `bash run.sh select`, `bash run.sh final --threads 8` (this step refuses to run a second time), and
  `python3 summary_table.py`. Logs are in `logs/`. A first timing attempt hung after 3 fits when a pool worker was
  lost (`logs/run_attempt0_timing_test.log`). The runner was switched to ProcessPoolExecutor and resumed.
  Those 3 fits were kept. They ran the same fit code with the same thread count (3).
