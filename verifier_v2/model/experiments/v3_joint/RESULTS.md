# v3_joint: one head for OPEN + INSIDE + TOGGLED_ON, leave-one-task-out (experiments 1 and 4)

Rules: `../PROTOCOL_V3.md`, `../v2_loto/PROTOCOL.md`. Implementation choices written before any result: `DESIGN.md`.
Sources: OPEN `features/9fef69e4b599e892`, INSIDE **v2** `features/c35f132610185082`, TOGGLED `features/6ef453ca33781003`.
Pool: 88,631 usable rows (OPEN 55,755 / INSIDE 26,237 / TOGGLED 6,639). There are 11 task folds (0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91).
Held-out tasks 11, 85 and 89 were never used.

## Input C and M1: resolved by the lead (PROTOCOL_V3 addendum, 2026-12-01)
Input C needs a negated-query zero-shot logit. Only OPEN has one in the cached features, so this run used input A only
(B and C skipped and logged). Per the addendum:
- C will be evaluated in the spatial LOTO run using the `counterpart_ext_*` texts.
- **M1 is merged into M2.** v3_joint gets no held-out evaluation of its own, and `final_eval/` was deliberately left
  unrun. The held-out tasks (INSIDE 85, TOGGLED_ON 89 never seen; OPEN 11 seen twice) are evaluated once, for the
  single model selected by LOTO across the v3_joint and spatial candidates. This run's LOTO results
  (`selection.json`) are one of those candidates.

## Experiment 1: LOTO, per predicate (mean fold balanced accuracy / AUROC)
Selected: `A_mlp256_do0.5_wd0.01_ep20`, macro balanced accuracy 0.687, macro AUROC 0.766. It is tied with its wd 1e-4 sibling.
Under the exact-AUROC tie-break reading, the selection would be that sibling.
| predicate (folds) | model | elapsed time (norm.) | zero-shot (LOTO thr.) | phase lookup | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|
| OPEN (5) | 0.713 / 0.820 | 0.606 / 0.615 | 0.517 / 0.700 (pair) | 0.641 | +0.108 | 3/5 (need 4) | **no** |
| INSIDE (6) | 0.687 / 0.672 | 0.724 / 0.745 | 0.686 / 0.742 (sigmoid) | 0.689 | −0.038 | 4/6 (need 5) | **no** |
| TOGGLED_ON (3) | 0.661 / 0.807 | 0.768 / 0.829 | 0.530 / 0.673 (sigmoid) | 0.785 | −0.107 | 1/3 (need 3) | **no** |
The majority baseline is 0.500 by construction. Per-fold numbers and the full ranking are in `selection.md` and `selection.json`.

**Verified:**
- No predicate meets the "visually verified" rule.
- OPEN has a large mean gap over elapsed time (+0.108), but it loses on tasks 8 and 67.
- INSIDE and TOGGLED_ON do worse than "how far into the episode are we" on average.
- Weak folds: INSIDE task 70 (0.41) and task 62 (0.49), TOGGLED task 77 (0.53), OPEN task 67 (0.54).
- Training jointly did not hurt OPEN: its LOTO balanced accuracy is 0.713, against 0.719 for v2's OPEN-only head.

**Interpretation:** the frozen-SigLIP head transfers unevenly across tasks. Elapsed time is a strong non-visual
cue for INSIDE and TOGGLED, because these tasks change state at a predictable point in the episode.

## Experiment 4: tracker for INSIDE (LOTO OOF, every frame including the 42% that are not_visible)
**How the tracker works:** it holds a yes/no belief per (episode, object pair). The belief flips to "inside" only after k
consecutive visible frames confidently say inside. It flips back after k confident "not inside" frames. When the object is hidden, the
belief carries over unchanged. k and the confidence margin were chosen on the other tasks: k = 3 and margin 0.5 logit for 5 of 6 folds.
| method (balanced accuracy vs simulator truth, mean over 6 folds) | all frames |
|---|---|
| tracker, parameters chosen on the other folds | **0.673** |
| per-frame model, hidden frames counted wrong | 0.423 |
| per-frame model, abstains on hidden frames (covers 58% of frames) | 0.686 (on the frames it covers) |
| per-frame model applied to hidden crops anyway | 0.630 |
| elapsed time (norm.) | 0.674 |
**Verified:**
- The tracker is right on hidden frames 69% of the time; the model alone is right on them 64% of the time.
- Over all frames, the tracker gives a large gain over a per-frame model that has to answer on hidden frames
  (0.42 → 0.67).
- The tracker only **ties** elapsed time (0.673 vs 0.674), and it inherits the per-frame model's failures on tasks 62 and 70.

**Interpretation:** memory is the right fix for occlusion, but it cannot add accuracy the per-frame model does not have.

## Files and reproduction
Files:
- `loto_v3.py` (derived from `loto_v2_copy.py`) and `run.sh`
- `oof_results.jsonl`, `oof_preds/`, `pred_index.parquet`
- `selection.json` and `selection.md`
- `tracker/`
- `logs/`
- `smoke_inside_v1/`: pipeline proof on INSIDE v1, 2 configs, not a result

Reproduce:
- `bash run.sh run --workers 4 --threads 3`. The run is resumable; it took 2.5 h on a shared node.
- `bash run.sh select`
- `bash run.sh tracker`
- `bash run.sh verify-snapshot --threads 3`: the epoch-5 snapshots matched fresh refits bitwise for 3 of 3 configs
  (`logs/verify_snapshot.json`). With 6 threads they are not bitwise equal (max logit diff 0.059, `logs/verify_snapshot_threads6.json`),
  so float sums depend on the thread count. M1 should use 3 threads to reproduce the selected fit exactly.

Data handling:
- Flags are `|`-separated in INSIDE and TOGGLED; they were normalised to `,`.
- 128 visible INSIDE `boundary_uncertain` rows were relabelled from the sign of `cavity_margin_m` and flagged `relabeled_hard`.
- not_visible rows were excluded from image training.
- Episodes shared across predicates sit in the same split, so test_episode does not leak.
