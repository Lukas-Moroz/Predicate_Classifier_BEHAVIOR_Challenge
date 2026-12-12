# ontop_loto: ONTOP (and NEXTTO / TOUCHING) in the frozen-SigLIP verifier -- implementation choices

Written 2026-12-01, BEFORE any ontop feature exists or any fit is run. Binding: `../PROTOCOL_V3.md`, `../v2_loto/PROTOCOL.md`,
`../v3_joint/DESIGN.md` (grid, folds, selection, baselines, "visually verified"). This file only records what is
specific to ONTOP. `v3_joint/loto_v3.py` is imported and patched in memory (`ontop_patch.py`), never edited.
Data are read-only (`data_relational/ontop_v2/`, truth-label rule, see its DATA_REPORT.md and RESUME.md "C: ONTOP_V2").

## Data
- Table `data_relational/ontop_v2/samples.parquet` (117,032 rows = 29,258 frame-pair crops x 4 predicates
  ontop/nextto/touching/under; sha256 prefix `c52c3500f3df8d92` -> features `model/features/c52c3500f3df8d92/`).
  Oracle (`sim_projected`) crops, head camera, frozen SigLIP-base, same extractor as inside_v2 (`model/train.sbatch extract`).
- Tasks: 67 (plates/sink, 8 eps), 70 (chicken_breast/plate, 8 eps), 85 (bowls+plates/sink, 4 eps) = `test_heldout_task`.
  **Pool = tasks 67 and 70 only. LOTO therefore has 2 folds.** This is a weak estimate: each fold trains on ONE task
  and tests on a different object pair and scene. Results are exploratory; no claim of generalisation beyond that.
- Predicates scored: **ontop (headline), nextto, touching (secondary, reported per question)**. `under` is dropped
  before fitting: its only positives are 203 task-70 rows, so fold 70 would have no training positive and fold 67 no
  test positive (undefined AUROC).
- Labels: unchanged simulator truth (no -1 present). Note: on task 70 `ontop` and `touching` labels are identical
  (contact-defined), so they are not independent evidence there.

## Training / evaluation filter ("usable")
- v3 filter unchanged: label != -1, no `near_occluder`, no `not_visible`.
- Added for ONTOP-table rows only: no `conflicting_referent` ("the plate" with two plates; 544 / 596 / 1,200 rows on
  task 67 for ontop/touching/nextto). Rows of other tables are never touched by this filter.
- **The requested exclusion of task-70 chicken_breast/plate rows (`needs_visual_check`) cannot be applied to
  training under LOTO:** the flag is on ALL 17,622 task-70 frame-pairs (every task-70 pair involves the chicken), so
  excluding them leaves one pool task, and fold 67 would have no training rows. Pre-registered alternative:
  - training keeps task-70 rows with their simulated labels (labels unchanged, per the truth-label rule);
  - **fold 67 = the clean-truth test** (tested on plates/sink; truth not flagged unstable) and is reported first;
  - **fold 70 = the unstable-truth test** (simulator ontop flickers while the plate is carried; lead verified 4 crop
    tiles with chicken visibly on the plate labelled 0), reported separately and labelled as such;
  - stable-truth slice inside each fold: rows WITHOUT `flicker` and WITHOUT `offset_ambiguous` (`analyze.py`).
  - sensitivity slices (threshold fixed at the selected one, never used for selection): conflicting_referent rows,
    not_visible rows (OOF logits exist for all pool rows).

## Arms
- **R (primary): relational-only head.** Sources = ontop_v2 only. Full v3 grid restricted to valid inputs: input A
  (B invalid with several predicates; C undefined, no counterpart template) -> 20 configs (ep5 read off ep20 fits)
  x 2 folds = 20 fits. Selection = v3 rule (macro over ontop/nextto/touching of mean fold balanced accuracy at one
  pooled-OOF threshold per predicate; tie-breaks 0.005 -> AUROC -> simplicity). Baselines as v3: majority, normalised
  elapsed time, zero-shot sigmoid (pair undefined), phase lookup. "Visually verified" per PROTOCOL_V3: gap >= 0.05
  and ahead in ceil(0.8*2) = 2 of 2 folds.
- **J (sensitivity, one config): ONTOP as 4th predicate in the v3 joint head.** Sources = v3 defaults (open_hard,
  inside_v2, toggled_v1) + ontop_v2; config fixed to the v3 winner `A_mlp256_do0.5_wd0.01_ep20` (+ its ep5 snapshot);
  folds = v3's 11 pool tasks (67 and 70 are already v3 folds). Reports (a) ontop/nextto/touching per fold, (b) the
  per-fold change for open/inside/toggled_on versus v3_joint's stored selection (interference check). No selection
  claim is made from J.
- Choice: **R is primary** -- it is cheap (2 folds), does not perturb the frozen v3 selection, and isolates the new
  predicates; J answers the separate question "does one shared head still work with ONTOP added" and is only a
  sensitivity check (one config, no grid, so its numbers are not selection-corrected).

## Not done here
- No held-out evaluation (task 85): `loto_ontop.py` refuses `final`/`tracker`. Held-out evaluation only at the single
  M2 milestone, after review with the owner.
- No change to labels, flags, the source table, or v3_joint outputs.

## Compute (estimates)
- Extraction: 117,032 crops at ~57 img/s (inside_v2 job 15691820: 56,765 rows in 954 s) -> ~35 min + setup;
  request 2 h. (Rows are 4x redundant -- one crop per predicate -- accepted to keep the standard extractor.)
- R: 20 fits on <= ~60k training rows, mlp256-ep20 ~10 min each at 3 threads -> < 1 h with 4 workers.
- J: 11 fits of mlp256-ep20 on ~150k training rows (v3 mean 733 s on ~80k) -> ~25 min each -> ~1.5 h with 4 workers.
- Memory: ~5 GB per worker for J (all four feature files). 4 workers -> request 48 GB.

## Caveat fixed before any real run (from the plumbing smoke, random stand-in features, n ~ 80 per predicate)
With only 2 folds, the PROTOCOL_V3 "visually verified" rule (gap >= 0.05, ahead in 2/2 folds) was passed by RANDOM
features in the smoke for 2 of 3 predicates. Therefore any R/J "YES" is reported as "passes the PROTOCOL_V3 rule on
2 folds (weak)" and is never called visually verified in a headline without the single M2 held-out evaluation.
The smoke numbers themselves mean nothing and are not reported (smoke/ is plumbing only).
