# Research-design audit: cabinet OPEN predicate pilot (task-0008)

Audit of the existing 10-episode dataset (`data/dataset/index_qc.parquet`) and the planned image-classifier run.
No model was trained; no dataset or training output was modified. Evidence files are in this directory and in
`../validation_v2/`; each number below names its source.

## 1. BDDL semantics: labels match the evaluator's definition

| Check | Result | Source |
|---|---|---|
| Evaluator path | `bddl_utils.PREDICATE_TO_STATE[Open] = object_states.Open`, called via `obj.states[Open].get_value()` | `OmniGibson/omnigibson/utils/bddl_utils.py:193,207` |
| Where joint metadata comes from | `DatasetObject.metadata` reads USD prim `customData["metadata"]`, **not** `misc/metadata.json` (the earlier derivation used the JSON file) | `objects/dataset_object.py:411-418` |
| `openable_joint_ids` / `openable_both_sides` in the USD | absent in local 3.9.0 and in archived 3.7.2rc1 and 3.9.0rc5 builds → default rule | `usd_open_metadata.jsonl` (validation_v2) |
| Default rule | all joints, direction +1, joint open if `q > lower + 0.05·(upper − lower)`; object open if **any** joint is open (single side) | `object_states/open_state.py` (3.9.2) |
| Container 3.9.3 (tensorized Warp) | same thresholds, OR over openable DOFs, AND across sides only when `both_sides` | `/behavior-src/.../open_state.py` |
| Our label | `open_target` = left OR right, f = 0.05, limits 0–110° | `extract_state_labels.py` |

**No definitional mismatch.** Remaining differences:
- **Per-door labels are not a BDDL predicate.** The evaluator only sees the OR; Codex's per-door heads and "joint exact-match" score a stricter, non-BDDL target. Use them only as auxiliary targets.
- **Simulator truth versus the visual meaning of "open".** BDDL calls a door open at 5.5°. A door resting at about 7° counts as open for hundreds of frames (episodes 1604 and 1609).
- **Labels come from stored state, not a simulator call.** The evaluator runs after a physics step on the loaded state. This is not replicated (no GPU), but closed doors rest at |q| < 4×10⁻⁷ and labels are stable to ±20% limit changes.
- **Asset build `bb9e8a` upper limit is unverified.** Its doors never reach the stop. Labels are robust to this anyway: 68–92 changed rows of 102,348 and the same 20 transitions at 0.8× and 1.2× (`limits_transitions_totals.json`).
- **The goal is existential over cabinets.** `open(top_cabinet_tynnnw_1)` is the atom for the grounding that all 10 demonstrators used. `top_cabinet_tynnnw_0` is never opened.

## 2. Task-phase confound: critical

Phase-only predictors use no pixels. They were fit on train episodes and scored on held-out episodes (`phase_baselines.json`).

| Predictor (v1 test: 1602, 1607, 1608) | All frames: bal. acc / closed-F1 | DOOR_SKILL slice: bal. acc / closed-F1 |
|---|---|---|
| B0 majority (accuracy 0.865) | 0.500 / 0.000 | 0.500 / 0.000 |
| **B1 elapsed time** (open iff 39 s ≤ t < 511 s; available online) | **0.898 / 0.857** | 0.816 / 0.728 |
| B2 normalized progress t/T (needs episode length) | 0.974 / 0.877 | 0.926 / 0.765 |
| **B3 skill state machine** (annotated stage + within-skill progress; a stage-tracker oracle) | **0.982 / 0.894** | **0.943 / 0.795** |

Results on the Codex split are the same within ±0.02.

- **Stage explains almost all of the label.** Elapsed time alone reaches balanced accuracy 0.90.
- **The DOOR_SKILL slice proposed earlier does not remove the confound.** B3 still reaches 0.94 there, because doors flip at a consistent fraction of each door skill.
- **What remains for pixels:** B3's 311 test errors, all inside open-door or close-door skills, a median 90 frames (3 s) from a flip. That is, the precise timing of the flip inside the skill.
- **A whole-image model cannot be credited with reading the door** unless it beats B3. Beating B0 shows nothing.

**Fair phase-only baseline.**
- Report B1 as the *online* comparator: it needs only elapsed time.
- Report B3 as the *stage-oracle* ceiling: it is what the team's existing stage tracker already provides.
- The informative comparison is image vs B3, and image + B3 vs B3 (stacked on validation).

**Most informative subset: same-phase distractor frames.**
- The adjacent cabinet `top_cabinet_tynnnw_0` is the same model and is closed in every frame.
- It is in frame in 14,195 sampled frames, including 8,702 mid-task frames where the target is open (`resolvability.json`).
- On crops of `_0` during mid-task, every phase prior predicts "open" and the truth is "closed". Only a model that reads the door can get these right.
- The second most informative subset is B3's residual frames, which are near flips.

## 3. Visual observability

Visibility is measured with depth, not the projection proxy (`visibility_strata.json`). Calibration is verified: on closed, unoccluded frames a median 98% of predicted cabinet pixels match measured depth, median error 3.1 cm (`depth_geometry_summary.json`).

| Stratum (34,116 sampled frames) | Frames |
|---|---|
| Genuinely visible: ≥ 16×16 px at 128², ≥ 50% not occluded by a nearer surface | **26,034** |
| In frustum, too small | 653 |
| In frustum, ≥ 50% occluded (depth-measured) | 52 |
| Not in frustum | 7,377 |

- **Visible cabinets are large:** a median 4,867 px, about 30% of the 128² image. Occlusion is rare.
- **Occlusion resolution limit:** measured on an 8-px grid (90×90 samples); thin occluders are not resolved.
- **Resolution is the real limit.** At the 5.5° threshold the door's free edge moves a median 1.3 px at 128² (10th–90th percentile 0.7–2.7 px; < 1 px in 31%, < 2 px in 75% of in-frame frames).
- **What 128² can and cannot do:**
  - It is sufficient for clear states: 24,765 visible frames have the most-open door at < 1% or > 15% of its range.
  - It is not sufficient to place the BDDL boundary: 1,269 visible frames fall in the 1–15% band.
  - Object crops from native 720² video raise the threshold motion to roughly 2–3 px. That is better, but still marginal.

## 4. Experiment validity

- **Split (6/1/3, v1): defensible for an in-distribution pilot.**
  - Splits are episode-disjoint, use distinct task instances, and show no near-duplicate leakage (cross-split near-duplicates 0–0.08% vs 0.64% within an episode at ≥ 10 s; `split_leakage_audit.json`).
  - Both recorder versions and both asset builds appear in train and test.
  - The Codex split's test set has only one build (`1826ce`, 3.7.0-alpha), and its validation set only the other; v1 is preferable.
  - Validation is a single episode, so checkpoint selection is noisy.
- **Three test episodes are enough for frame-level metrics with episode-bootstrap CIs** (B3 per-episode balanced accuracy 0.976–0.986 shows low between-episode spread for priors). They are **not enough for transition claims**: 3 openings + 3 closings at cabinet level, 12 per-door events.
- **Transitions:** every episode has exactly one opening and one closing, all inside the annotated skill windows. Ordering never varies (open → place × 3 → close), so the data contains no off-nominal states (re-opening, failed close, door left open).
- **Scope:** one scene, one cabinet model, one task. All test frames are as similar to training frames as to other parts of their own episode (nearest-neighbor median 15 vs 17).

**Justified conclusions (if results support them):**
- A CNN distinguishes clearly open from clearly closed states of this cabinet in held-out demos of the same scene.
- It does so **beyond** stage priors, but only if it beats B3 on the distractor and residual slices.

**Not justified:**
- Generalization to other cabinets, scenes or tasks.
- Agreement with BDDL at the threshold.
- Transition-timing accuracy (n = 6).
- Any claim about usefulness for progress tracking or failure detection: the demos are success-only and monotone.

## 5. Connection to the research goal

The goal is RGB predicate estimates whose temporal changes mark task progress. Here the target is OPEN(target cabinet), and all 20 of its flips fall inside the annotated open-door and close-door skills, so predicate changes do align with stage boundaries. The same alignment is the confound: on successful, monotone demonstrations, a stage tracker already "knows" the predicate. A predicate classifier adds value only where stage and physical state disagree:
1. **Verification:** the skill ended but the door did not open or close, or reopened.
2. **Completion timing:** detecting when the physical effect happened, independent of skill boundaries.
3. **Transfer:** recognizing the same predicate on other objects and tasks, where no stage prior exists.

The pilot can test (3) in a weak form, via object conditioning and the same-model distractor. It cannot test (1) without off-nominal data. Candidate sources:
- **Raw `rollbacks` groups:** discarded teleop branches with full state (episode 80010 has 7). They have no published RGB, so rendering needs a GPU replay.
- **Policy failures with recorded state:** the existing pi0.5 outputs have video only.

## Critical flaws

1. **Label ≈ stage.** Elapsed time reaches balanced accuracy 0.90 and the stage oracle 0.98. A whole-image classifier evaluated against majority (B0) would report strong numbers that do not show predicate perception.
2. **No object conditioning.** The input never says which cabinet is asked about. The label is a property of one fixed object, so the model cannot be queried on the visible distractor and cannot generalize as a *predicate* classifier.
3. **The decision boundary is below input resolution.** It spans about 1.3 px at 128². The only signal left after phase priors (flip timing) is the part the input cannot resolve.
4. **Tiny event count.** 6 test events, one scene, one cabinet instance; only in-distribution, frame-level claims are supportable.

## Necessary corrections before training

1. **Make the input object-conditioned.** Crop around the projected bbox of the queried cabinet from the native 720² RGB (bbox geometry is validated). Add same-model distractor crops of `top_cabinet_tynnnw_0`, labeled with the same Open rule (always closed). This is a new derived dataset; existing files stay untouched.
2. **Primary target = BDDL OR.** Per-door labels and the continuous openness fraction serve as auxiliary targets only.
3. **Replace B0 as the comparator** with B1 (online) and B3 (stage oracle), and add an image + B3 stacking test.
4. **Stratify evaluation by openness margin:** clear (< 1% or > 15%) vs ambiguous band. Score the ambiguous band and the ±3-frame transition flags separately, not in the headline.
5. **Use the v1 split.** Report per-episode metrics with episode-bootstrap CIs, and add 10-fold leave-one-episode-out runs if compute allows. Report event-level results descriptively only.
6. **Restrict the headline metrics to genuinely visible frames** (depth-measured). Report not-visible frames separately as simulator-truth-only.

## Recommended evaluation protocol

| Slice | Purpose | v1 test support |
|---|---|---|
| A. Distractor crops of `_0`, mid-task (phase says open, truth closed) | Does the model read the door? Primary. | 4,117 test frames with `_0` in frame |
| B. Target crops, genuinely visible, clear margin | Clean open vs closed accuracy | Subset of 7,199 visible test frames |
| C. B3-residual frames (target) | Information beyond the stage oracle | 311 |
| D. Ambiguous band + transition-flagged frames | Threshold behavior (report, don't optimize) | about 1,269 visible across all splits |
| E. Event-level flip-time error vs B3's flip estimate | Progress relevance (descriptive, n = 6) | 6 events |

Report for each slice:
- balanced accuracy, plus precision, recall and F1 for both classes, and the confusion matrix;
- B0, B1 and B3 on the same frames;
- episode-bootstrap 95% CIs.

## Recommendation

**NO-GO** for the run as planned (whole 128² frame, per-door heads, majority baseline). Its results could not distinguish predicate perception from stage recognition.

**GO** for a revised minimal pilot on the same 10 episodes, after corrections 1–3: object-conditioned crops with the same-model distractor, the cabinet-level OR target, and phase baselines. The existing labels, synchronization, calibration and split are sound enough for that. The only new data work is re-cropping RGB from the already-downloaded video.
