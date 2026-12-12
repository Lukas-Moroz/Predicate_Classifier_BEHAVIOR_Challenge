# Protocol v3: rules for every experiment after v2 (fixed 2026-11-30 ~21:00 UTC, before any v3 result)

## Main generalization metric
The held-out task of each predicate has now been looked at (OPEN twice). From here on, the **primary** transfer
metric is **leave-one-task-out (LOTO) over the non-held-out tasks**, as defined in `v2_loto/PROTOCOL.md`:
per-predicate mean fold balanced accuracy with one global pooled-OOF threshold; AUROC secondary.
Held-out tasks (`test_heldout_task`) and `test_episode` are evaluated **once per milestone** (listed below), never
used for any choice, and reported alongside LOTO.

## Baselines (always computed under the same LOTO folds)
Majority; normalized elapsed time; zero-shot SigLIP (LOTO-calibrated threshold). Phase lookup where phase names exist.

## Decision rule "visually verified" (fixed now)
A predicate counts as visually verified by a model when its LOTO mean balanced accuracy beats the LOTO
normalized-elapsed-time baseline by **≥ 0.05**, with the model ahead in **≥ 4 of 5** folds (or ≥ 80 % of folds).
Only visually verified predicates go into rollout (shadow-mode) experiments.

## Experiments covered (each picks its config ONLY by LOTO on the selection pool)
1. **v3_joint:** one model on OPEN + INSIDE + TOGGLED_ON (inputs A and C from v2; B is invalid with several
   predicates). Same grid as v2. Report per predicate and the macro mean. Selection uses the macro mean over
   predicates of per-predicate LOTO balanced accuracy.
2. **spatial:** the same, with spatial SigLIP features (pooled patch grid 2×2 and 4×4 plus the global embedding),
   the same grid, and an extra head "attention over grid cells" (1 layer). Encoders: siglip-base-patch16-384 (current)
   and, if it fits on the RTX 5000, siglip-so400m-patch14-384.
3. **grounding:** non-privileged crops from an open-vocabulary detector are compared with simulator-projected crops.
   The reported quantity is the change in LOTO balanced accuracy when detector crops replace oracle crops for the
   selected model.
4. **memory/tracker:** frame predictions → latch rule (set after k consecutive confident visible positives, clear
   after k confident visible negatives). k and the confidence threshold are chosen by LOTO; scored on all frames,
   including `not_visible`, against simulator truth.

## Addendum 2026-12-01 (decided after v3_joint LOTO, before ANY held-out evaluation of INSIDE/TOGGLED_ON)
- Input C needs a negated-query zero-shot logit. Only OPEN had a template, so v3_joint ran input A only (B and C
  skipped and logged). C will be evaluated in the spatial LOTO run using the spatial features' `counterpart_ext_*`
  texts ("… is not inside", "… is turned off"), which were defined before any result that uses them.
- **M1 is merged into M2:** no held-out evaluation for the intermediate v3_joint model. The held-out tasks (INSIDE 85,
  TOGGLED_ON 89 never seen; OPEN 11 seen twice) are evaluated ONCE, for the single model selected by LOTO across
  the v3_joint and spatial candidates. This uses the held-out sets fewer times, so it is stricter.

## Milestones (held-out evaluation happens only here)
M1 v3_joint selected · M2 best spatial/encoder variant selected · M3 grounding swap · M4 tracker.
Every report states which held-out sets had already been seen before that milestone.
