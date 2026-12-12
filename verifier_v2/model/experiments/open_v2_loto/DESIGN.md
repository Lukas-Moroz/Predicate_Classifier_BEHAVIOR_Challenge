# open_v2_loto: LOTO selection on the scaled-up OPEN dataset — DESIGN

Written 2026-12-01, BEFORE any result of this experiment exists (no feature file of `868c803f10b2c2c1` had been read; the
only runs made while preparing it were plumbing checks on the OLD OPEN features, see "Plumbing check").
Binding, unchanged: `../PROTOCOL_V3.md` (incl. the 2026-12-01 addendum), `../v2_loto/PROTOCOL.md`, `../v3_joint/DESIGN.md` (data rules).
This file records only implementation choices. The candidate list below is complete and fixed now; nothing is added after a result is seen.

## Data
- Table: `train_sets/open_v2/samples.parquet` (+ `samples_extra.parquet`), a snapshot of `data_open_v2/` (sha256 `868c803f…7945cb9`, equal to the
  feature dir name `868c803f10b2c2c1`). 389,898 rows, 28 tasks, 4 scenes, predicate OPEN only.
- Features: `model/features/868c803f10b2c2c1/features.pt` (extraction job 15697612, google/siglip-base-patch16-384, same encoder as v1–v3).
  `load_data` verifies that the table sha256 equals the features' `data_sha256` and the encoder identity.
- Read through `v3_joint/loto_v3.load_data` (imported, not edited): flags are `,`-separated here (no `|`), `usable` = `label != -1`
  & no `near_occluder`, `pool` = split in {train, val} of non-held-out tasks, `t_norm`, `role` from `samples_extra`.
  `not_visible` does not occur in OPEN. There is no INSIDE relabelling.
- Held-out tasks, derived from the table's `test_heldout_task` rows: **11, 82, 83, 86** (excluded from the pool, never used for any choice).
  `test_episode` rows are not in the pool either.
- Pool: 280,377 rows, 248,011 usable (64,836 positive) in **24 task folds** (28 tasks − 4 held out; the prompt said "~28", the real count is 24).
  Usable rows per task: 3.4k–17.0k. Positive rate per task: 0.10 (task 64) … 0.52 (task 8).
- Scenes in the pool: house_double_floor_lower, house_single_floor, restaurant_diner (Rs_int is entirely held out).
  Consequence for interpretation: every left-out task shares its scene with at least 2 training tasks
  (pool tasks per scene: house_single_floor 13, house_double_floor_lower 8, restaurant_diner 3), so LOTO here measures mostly new-task-in-seen-scene transfer, not new scene. State this when reporting.

## Folds and metric (as v3_joint, one predicate)
- Leave one `task_id` out; fit on the other 23 tasks' usable pool rows; OOF logits for every pool row of the left-out task.
- Score = mean over the 24 folds of balanced accuracy at ONE threshold = argmax balanced accuracy on the pooled OOF logits (`common.best_threshold`).
  AUROC (mean fold) is the secondary. Selection = `loto_v3.cmd_select` (tie within 0.005 on bacc, then AUROC, then simpler head / fewer epochs).
  With a single predicate the macro mean equals the OPEN score.
- Baselines under the same folds and rows: majority, normalised elapsed time, zero-shot SigLIP (pair and sigmoid, LOTO-calibrated threshold), phase lookup.
- "Visually verified" (PROTOCOL_V3): gap to elapsed time ≥ 0.05 AND the model ahead in ≥ ceil(0.8 × 24) = **20 of 24** folds.
- Pooled-OOF thresholds are global; 24 folds make the threshold choice much more stable than in v3_joint's 5 OPEN folds (reported, not tuned).

## Reduced grid (complete list: 7 fits per fold, + 7 free epoch-5 readings = 14 config ids)
Full v2 grid = 60 configs × 24 folds; v3_joint ran 20 (input A) × 11 folds in 2.5 h at 80k training rows/fold. Here a fold trains on ~237k rows
(≈3×), and one MLP-256 ep20 fit was ~600 s there (≈1,800 s here), so the full grid is impractical. Reduced grid = the v3_joint winner plus 6 neighbours.
Every fit is ep20; its epoch-5 snapshot is stored as the sibling `_ep5` config exactly as in v3_joint (bitwise-verified there at 3 threads).

| # | config id (ep20; `_ep5` is read off the same fit) | why it is in the list |
|---|---|---|
| 1 | `A_mlp256_do0.5_wd0.01` | **v3_joint winner** (macro 0.687; OPEN-only 0.713) |
| 2 | `A_mlp256_do0.5_wd0.0001` | its tied sibling (v3_joint rank 2: weight decay neighbour) |
| 3 | `A_mlp64_do0.5_wd0.01` | head-size neighbour (v3_joint rank 4, 7× cheaper) |
| 4 | `A_linear_wd0.01` | simplest head with the same input (is the MLP needed with 237k rows?) |
| 5 | `B_linear_wd0.0001` | **v2_loto OPEN-only winner** (image embedding only, linear). Must be in the list: this run is single-predicate, where B is valid (PROTOCOL_V3 excludes B only for several predicates) |
| 6 | `B_mlp256_do0.5_wd0.01` | the v3_joint winner head on image-only input (separates input from head effects) |
| 7 | `C_mlp256_do0.5_wd0.01` | the v3_joint winner head + zero-shot logits for "open" and its "closed" counterpart (C is defined for OPEN: `common.counterpart_query`) |

Dropout 0.2 and the other epoch/weight-decay combinations are not run. If the selected config is at the edge of this list (e.g. wins as #4 or #5),
that is a result to report, and any wider grid would need a new DESIGN written before it is run. The numbers of v3_joint (which used input A only and three
predicates) are not directly comparable to this experiment's.

## Implementation
- `loto_open_v2.py` imports `v3_joint/loto_v3.py` (module `loto_v3`, never edited) and `open_v2_patch.py` which (a) overrides `valid_configs` with the list above,
  (b) wraps `load_data` to add input B = the image-embedding columns of A (a view, no extra memory), (c) sets `DEFAULT_SOURCES`, (d) renames the title of
  `selection.md`. The spawn workers import `open_v2_patch` through the patched initializer, so the same patches apply in the workers.
- The wrapper accepts only `run`, `select`, `verify-snapshot`. **`final` and `tracker` are refused**: no held-out evaluation until the single M2 milestone
  (PROTOCOL_V3 addendum: held-out tasks are evaluated once, for the model selected across v3_joint, spatial and this experiment's LOTO candidates).
- Determinism as v3_joint: `set_determinism(0, "strict")`, 3 torch threads per worker (bitwise-reproducible), seed 0, lr 1e-3, batch 256,
  class-weighted BCE, AdamW. Resumable: one JSON line per (config, fold) in `oof_results.jsonl`.
- Memory: a worker holds A and C (2 × 389,898 × 2,306 float32 ≈ 7.2 GB) plus the table. 8 workers ≈ 75 GB; the sbatch asks 128 GB. The
  first log lines print the worker count; check peak RSS with `sacct -j <id> -o MaxRSS` and lower `WORKERS` if it is near the limit.
- Cost estimate (from v3_joint timings, scaled by rows, NOT measured on this data): MLP-256 fits ≈ 0.5 h each × (3 A/C + 1 B at ≈⅓ cost) × 24 folds ≈ 40 worker-hours,
  MLP-64 ≈ 1.6 worker-hours, linear ≈ 0.3 worker-hours; with 8 workers × 3 threads ≈ 5–6 h wall. Time limit 12 h, `--requeue`, resumable.

## Not decided here (owner)
- Whether to widen the grid after seeing which config wins.
- Whether M2 compares this experiment's selected model against v3_joint and spatial candidates by LOTO on the same folds (the folds differ: 24 here, 11 there, so
  the comparison is by the held-out-free LOTO score of OPEN only, with the caveat that the task sets differ).

## Plumbing check (allowed before this file's results; not a result)
`run --smoke` (2 linear configs) was run once on the OLD OPEN features (`9fef69e4b599e892`, `train_sets/open_hard`) into a scratch directory outside this
folder, to prove that the patches reach the workers and that B and A inputs fit. Its numbers are not used for any choice.

Plumbing result (2026-12-01): `run --smoke` and `select --smoke` completed on the old OPEN features (5 folds). The patched grid reached the spawn workers, input B fitted,
and `B_linear_wd0.0001_ep20` reproduced v2_loto's mean fold balanced accuracy **0.719** (this independently checks the B view and the imported v3 code path against v2).
`final` and `tracker` are refused by the wrapper (checked). Scratch output: `/tmp/claude-0/-mnt-lustre-koa-scratch-lmoroz-BEHAVIOR-1K-lukas-testing-predicate-classifier/fcbbd965-8f99-4ca9-b854-596e89ea946d/scratchpad/plumb` (outside the project).
