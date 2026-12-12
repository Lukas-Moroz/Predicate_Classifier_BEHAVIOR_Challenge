# grounding/loto_detector: LOTO with detector crops instead of oracle crops (PROTOCOL_V3 experiment 3)

Written 2026-12-01 BEFORE any detector-crop LOTO result. Binding: `../../model/experiments/PROTOCOL_V3.md` (exp. 3),
`../../model/experiments/v3_joint/DESIGN.md` (everything not restated here). Held-out tasks (11, 85, 89) are NOT evaluated.
This folder is the only thing written. `v3_joint/loto_v3.py` is imported, not edited. No jobs are submitted (CPU, dev node).

## Question
For the model already selected by v3_joint, how much does LOTO balanced accuracy / AUROC change per predicate when the
simulator-projected ("oracle") crop is replaced by the OWLv2 detector crop (`../detector_sets/owlv2_cfd3195b`, tau 0.01, top1)?

## Data (feature dir -> dataset, from each `manifest.json` `data_path`)
| detector-crop features | table | oracle-crop features (v3_joint) |
|---|---|---|
| `model/features/40cd097b8b75a743` | detector_sets/.../open_hard | `9fef69e4b599e892` |
| `model/features/32bd5e41ad55a408` | detector_sets/.../inside_v2 | `c35f132610185082` |
| `model/features/77044bf2a8e3e061` | detector_sets/.../toggled_v1 | `6ef453ca33781003` |
Checked before running: detector tables have the same rows, order, sample_ids, labels, splits as the oracle tables; only
`crop_*`, `crop_source` and (INSIDE, TOGGLED) the `flags` column (added `no_detection*`) differ. The detector dirs have no
`samples_extra.parquet` (role, cavity_margin_m, label_geometry), which `load_data` reads next to the table. `tables/<ds>/` holds
symlinks to the detector `samples.parquet` and to the oracle `samples_extra.parquet` (row keys identical, asserted at run time).
Nothing else about the data handling changes, so the label rule, usable mask, pool, folds (11 tasks) and relabeling are those of v3_joint.
`no_detection*` rows are KEPT in training and evaluation (the detector fell back to the full frame); they are not excluded by the
training filter (v3_joint filter = `label != -1`, not `near_occluder`, not `not_visible`).

## Model and fit
Config `A_mlp256_do0.5_wd0.01_ep20`, input A, 3 torch threads, seed 0, strict determinism: `loto_v3.fit_predict` via import, same
training rows per fold as v3_joint. Because v3_joint's own OOF logits are stored (`oof_preds/`), the oracle side is NOT refit:
one fold is refit with the oracle features as a check that this pipeline reproduces the stored logits (reported).

## Metrics (per predicate, same definitions as v3_joint `per_predicate_scores`)
- LOTO mean fold balanced accuracy at ONE pooled-OOF threshold per predicate (re-chosen on the detector logits: primary);
  mean fold AUROC. Delta = detector minus oracle, per predicate and per fold. Sensitivity: detector logits at the ORACLE threshold.
- Baselines recomputed on the detector data with the same code (`loto_baselines`): elapsed time, phase, majority do not depend on crops
  (identical to v3_joint, asserted); zero-shot SigLIP changes with the crop and is reported.
- "Visually verified" rule re-evaluated with the detector model (reported, not a new decision).
- Uncertainty: per-fold deltas and the number of folds where the detector is worse. No significance claim: 3-6 folds per predicate.

## Slices (evaluated on the usable LOTO pool rows only, oracle and detector OOF logits at their own pooled thresholds)
1. `no_detection`: rows whose detector flags contain `no_detection`, `no_detection_item` or `no_detection_container`
   (INSIDE, TOGGLED only; OPEN has none because tau 0.01 always returns a box). Compare against unflagged rows of the same predicate.
   Reported: n, positives, accuracy (balanced accuracy when both classes occur) for oracle and detector, and the share of
   rows whose predicted class changes.
2. `instance confusion`: there is NO stored instance-confusion flag. Defined here, before results, from `detector_extra.parquet`:
   a row is "confused" if the centre of the selected detector box for the queried object lies OUTSIDE the oracle crop box
   (OPEN, TOGGLED: the one object box; INSIDE: the item box OR the container box). Secondary definition: IoU(detector crop, oracle crop) < 0.3.
   Rows with no detection are excluded from this slice (they are slice 1). It is a proxy: the oracle crop is a padded closed-state AABB
   (grounding RESULTS.md), so a centre outside it means the detector chose another object or a displaced box. Reported per predicate
   like slice 1, plus OPEN split by object role (target/distractor), where look-alike cabinets cause the confusion.

## Not done / out of scope
Held-out tasks and test_episode; any change of config, grid, folds, thresholds-by-task; tracker; new detector settings.
