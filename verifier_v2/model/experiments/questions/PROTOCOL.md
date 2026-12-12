# Auxiliary questions: protocol (written 2026-12-01, BEFORE any question-row model was trained or scored)

Owner: this folder only (`model/experiments/questions/`). Binding documents: `../PROTOCOL_V3.md`, `../v2_loto/PROTOCOL.md`,
`../v3_joint/DESIGN.md`, `RESUME.md` DECISIONS 2026-12-01 ("Approach D", "Auxiliary questions"). This file changes none of them.

## What was looked at before writing this (honesty note)
Only data inspection, no model output: sidecar column lists, flag counts, label counts per task, quantiles of `open_frac` and
`cavity_margin_m` in the pool, and a throughput benchmark of the head on random tensors. The depth thresholds below were
fixed after seeing that `cavity_margin_m` of inside=1 rows is small (median 3.9 cm, 95th percentile 8.6 cm), so that
the questions have positives in several folds. No threshold, text or rule was tuned on a model score.

## Scope and what stays fixed
- **Headline results stay the original question** (`the X is open`, `the A is inside the B`, `the X is turned on`): LOTO mean
  fold balanced accuracy per predicate with one pooled-OOF threshold per predicate, exactly as `loto_v3.per_predicate_scores`.
  Auxiliary questions are reported per question, never averaged into the headline, and never used for selection.
- **Settings are chosen by leave-one-task-out only**, on the pool, by the headline metric of the ORIGINAL question
  (`loto_v3.choose`, same tie rule). No auxiliary-question metric, no tracker metric, and no held-out result enters any choice.
- **Held-out tasks stay untouched**: `split == test_heldout_task` (OPEN 11, 82, 83, 86; INSIDE 85; TOGGLED 89) and `test_episode`
  rows are loaded only to be dropped. Nothing in this folder scores, trains on, or plots them. No M-milestone run happens here.
- Data: ONLY `train_sets/open_v2_truth`, `train_sets/inside_v2_truth`, `train_sets/toggled_v1` (labels = simulator truth, zero -1;
  flags are flags). Pool = `split in {train, val}` of non-held-out tasks. Folds = one per task with at least one usable
  original-question row (as `loto_v3.folds`), a task with several predicates is one fold.

## Image features: reused, never re-extracted
Every sample is one unique crop (`sample_id` is unique per (frame, camera, crop, args); checked: 389,898 / 56,765 / 9,905 unique
crops = rows). Feature rows are keyed by `sample_id`. The cached SigLIP-base image embeddings are used as they are:

| truth set | features (job output, read-only) | check |
|---|---|---|
| open_v2_truth | `model/features/868c803f10b2c2c1` (extracted from `open_v2`) | sample_ids identical, crop boxes/query/split/task/frame identical, 2,446 labels differ (the truth relabel) |
| inside_v2_truth | `model/features/c35f132610185082` (from `inside_v2`) | same; 23,240 labels differ |
| toggled_v1 | `model/features/6ef453ca33781003` | identical table |

The builder re-asserts these facts and uses the truth tables' labels and flags (NOT the labels stored in `features.pt`, which are
the pre-truth ones). A question row = (feature row of that crop, question text id, question label). Only new text embeddings are
computed (SigLIP text tower on CPU, the same pinned checkpoint, `common.encode_texts`, padding max_length 64). Sanity check before
use: re-embedding the 3 + 10 + 4 original query texts must reproduce the cached `txt_emb` (max abs diff reported; abort above 1e-4).
Model input is the existing input A: `[img, txt, img*txt]` (2304-d) with `txt` the question embedding.

## Question list and label sources (complete; `{X}` etc. come from regex on the original `query_text`: OPEN `the {X} is open`,
INSIDE `the {A} is inside the {B}`, TOGGLED `the {X} is turned on`; all rows must match)

Notation: `y0` = original truth label of the row; flags are from the truth tables' `flags` column (`,` and `|` normalised to `,`).
"undefined" means the source has no such flag/column, so NO row is created (never filled with 0).

### Q0 original (headline)
`the {X} is open` / `the {A} is inside the {B}` / `the {X} is turned on`, label `y0`. Training/scoring filter as in v3_joint:
`label>=0`, no `near_occluder`, no `not_visible`.

### Q1 visibility: `the {X} is visible` (OPEN, TOGGLED: X; INSIDE: A)
| source | label |
|---|---|
| INSIDE | 1 iff `not_visible` not in flags (equals sidecar `visible`; checked to agree on all pool rows). `not_visible` = depth test says item or container is not seen in the crop. |
| OPEN | 1 iff `near_occluder` not in flags (`near_occluder` = more than 50 % of the box rays see anything in front; `frac_near_any>0.5` agrees on all pool rows). `partly_occluded` rows stay 1. |
| TOGGLED | undefined (no visibility/occluder flag; `led_not_yet_visible` is about the indicator, not the object) |
Filter: none (the flags ARE the label; every pool row of the source participates). Variant text (registered now, scored only as a
paraphrase of Q1): `the {A} is visible inside the {B}` (INSIDE) as written in RESUME DECISIONS; same label as Q1.

### Q2 degree / depth
| id | text | label | defined for |
|---|---|---|---|
| Q2a/b/c | `the {X} is at least {25,50,75} percent open` | `open_frac >= 0.25 / 0.50 / 0.75` (sidecar `open_frac`, simulator joint fraction) | OPEN |
| Q2d | `the {A} is at least 2 cm inside the {B}` | `cavity_margin_m >= 0.02` | INSIDE |
| Q2e | `the {A} is at least 5 cm inside the {B}` | `cavity_margin_m >= 0.05` | INSIDE |
Filter: as Q0 (no `near_occluder`, no `not_visible`). `label_geometry == (cavity_margin_m > 0)` holds on all rows (asserted).
Both depth thresholds are fixed now and both are reported. TOGGLED: undefined.

### Q3 occluded by something: `the {X} is occluded by something`
OPEN only: 1 iff `near_occluder` in flags. (Exact complement of the OPEN Q1 label by construction; kept as a separate text so
that the phrasing pair can be checked for consistency.) INSIDE, TOGGLED: undefined (no occluder flag). Filter: none.

### Q4 object in crop: `most of the {X} is in the image` (INSIDE: A)
Label 1 iff `crop_clipped` not in flags (`crop_clipped` = fewer than 60 % of the projected box inside the image; OPEN `in_frac<0.6`
agrees on all pool rows). OPEN and TOGGLED only. INSIDE: undefined (the INSIDE builder has no crop flag). Filter: none.

### Q5 paraphrases (label `y0`) and complements (label `1-y0`), filter as Q0
| source | paraphrases (same label) | complements (flipped label) |
|---|---|---|
| OPEN | `the {X} is currently open`, `the {X} has been opened`, `the {X} is not closed` | `the {X} is closed`, `the {X} is shut`, `the {X} is not open` |
| INSIDE | `the {A} is in the {B}`, `the {A} is contained in the {B}`, `the {A} is within the {B}` | `the {A} is not inside the {B}`, `the {A} is outside the {B}`, `the {A} is not in the {B}` |
| TOGGLED | `the {X} is on`, `the {X} is switched on`, `the {X} is powered on` | `the {X} is turned off`, `the {X} is off`, `the {X} is not turned on` |

### Not included
Contact/touching (no label in these three sets), phase-like or time-based questions (decision), degree questions for TOGGLED,
anything for the held-out tasks.

## Arms (all LOTO, same folds, same trainer, same image features)
- **A0** original questions only (control, retrained here on the truth sets with the new trainer; v3_joint numbers used
  `open_hard`, a different and smaller OPEN set, so they are cited for context only, not as the comparator).
- **A1** Q0 + Q1 (the requested visibility experiment).
- **A2** (secondary, only if A0 and A1 are finished) Q0 + every question above. Reported per question.

## Trainer (reuses `v3_joint/loto_v3.py` by import; model/*.py are imported, never edited)
Imported unchanged: `fit_predict` (for the equivalence test), `folds`, `fold_eval`, `per_predicate_scores`, `choose`, `flag_mask`,
`visually_verified`, `latch`, grid constants. New: (1) rows are `(feature row, question id, label)`, the 2304-d input is built per
batch (a 4-million-row dense matrix does not fit); (2) `pos_weight` is computed per question GROUP on the training rows (a single
pool-wide `pos_weight` is wrong when questions have different base rates). With one group this is exactly `loto_v3.fit_predict`,
checked by a test before any run (logits must be bitwise equal on a toy problem); (3) per epoch the model sees all usable Q0
rows plus a seeded random sample of auxiliary rows of size min(#aux, #Q0 usable) (A1: all Q1 rows when fewer; A2: sampled), the same
for every fold. Otherwise identical to v3 (AdamW lr 1e-3, batch 256, seed 0, class-weighted BCE, ep5 read from the ep20 fit
snapshot, strict determinism).
Grid (compute-reduced, fixed now): head in {mlp64, mlp256}, dropout 0.5, weight decay 1e-2, epochs in {5, 20} = 4 configs per arm
(= the v3_joint winner family; the v3 grid gave 0.687 for `mlp256_do0.5_wd0.01_ep20` and ties within 0.005). Selection per arm
by the headline macro bacc, tie rule of `loto_v3.choose`. Primary A1-vs-A0 comparison is paired at the same config; the
selected-vs-selected comparison is also given.

## Scoring
- Every question: LOTO OOF logits for every pool row where the question is defined (also rows excluded from training); one
  pooled-OOF threshold per (question, source predicate); per-fold balanced accuracy and AUROC at that threshold; a (question, fold)
  is scored only with at least 20 positives and 20 negatives among its rows (rule fixed now); report mean over scored folds and
  the number of scored folds.
- Paraphrase/complement consistency: for each Q0 row, correlation and sign agreement of the logit with its paraphrases, and
  agreement of the complement logit sign with the opposite of the Q0 sign (reported only in A2).
- Baselines for context in the same folds: majority (0.5), normalised elapsed time for the headline (as v3), and for Q1 the
  trivial per-task prior.

## Visibility vs the confidence-threshold tracker (INSIDE, the requested experiment)
Same frames and scoring as `v3_joint/tracker/tracker.md`: INSIDE pool frames of non-held-out tasks, per (source, task, episode,
pair) sequences in frame order, truth = `label_geometry` on ALL frames including `not_visible`, score = per-frame balanced
accuracy, mean over LOTO folds (task). The existing latch rule (`loto_v3.latch`) and grids (k in 1,2,3,5,8,12; delta in 0,0.5,1,2,3) are used.
Logits are OOF logits of the Q0 INSIDE question. Methods:
- **B (baseline, deployable):** confidence-threshold latch with NO visibility information: every frame is an observation; the latch
  sets after k consecutive logit-thr >= delta and clears after k consecutive <= -delta; frames in between reset counters.
  (k, delta) chosen nested LOTO (other folds choose, left-out fold scores) and globally.
- **D (visibility as a question):** a frame is an observation only if its Q1 OOF logit >= tau_v; other frames are skipped (state
  held, counters untouched, as v3 handles `not_visible`). tau_v = pooled-OOF best-bacc threshold of Q1 on INSIDE + shift in
  {-1, 0, +1, +2}; (k, delta, shift) chosen nested LOTO and globally. Logits for Q0 and Q1 come from the same arm-A1 model.
- **B_oracle (upper bound, not deployable):** the v3_joint rule that skips the TRUE `not_visible` frames (reproduced on the A0 logits;
  the v3_joint file value 0.673 nested / 0.680 global is quoted for reference, it used other training data).
- Also reported: per-frame model with all frames, per-frame with predicted-invisible frames abstained (coverage reported),
  normalised elapsed time baseline, and Q1 quality on INSIDE (balanced accuracy / AUROC for `not_visible`, per fold).
- **Pre-registered reading:** D counts as better than B only if its nested-LOTO mean fold balanced accuracy exceeds B's by at
  least 0.02 AND D wins in at least 4 of the 6 INSIDE folds. Otherwise the report says "no evidence that the visibility
  question helps the tracker". Per-fold values are always shown; no p-values are claimed with 6 folds. A1's headline cost
  (A1 minus A0, per predicate) is reported next to it; a macro drop of more than 0.02 is called out as a cost.

## Outputs, logging, rules
Everything is written under this folder: `PROTOCOL.md` (this file), `build_questions.py`, `loto_q.py`, `tracker_q.py`, `run.sh`,
`questions/` data (parquet with row index arrays, `text_emb.pt` with the new text embeddings, `manifest.json` with SHA-256s of
every input and output), `logs/` (every command, config, host info, seeds), `oof/`, `RESULTS.md`. Existing experiment folders are
read-only here. No job is submitted; CPU runs are started from a shell with `run.sh` and are resumable (one JSON line per
(config, fold)). Verified findings, hypotheses and unresolved items are labelled separately in `RESULTS.md`. If a deviation from
this protocol is needed it is written in `DEVIATIONS.md` with the reason and the time, before the affected run is read.

## ADDENDUM 2026-12-01 (user request received while the CPU smoke run of the pipeline was already running; the smoke run is
## a pipeline proof into `smoke/`, its numbers are never read for any choice; no experiment output existed when this was written)

### Q6 hard negative "held at/above the opening" (inside): exact rule, and why it is NOT built now
Text: `the {A} is being held above or at the opening of the {B}`. Rule (simulator truth only, flags are not labels):
`label = 1` iff ALL of: (a) object A is held by a gripper at that aligned frame (replay hand-held state), (b) the centre of A is within
margin `m = 0.05 m` of the container's opening/cavity boundary, i.e. `-m <= cavity_margin_m <= 0` (signed margin in the
`inside_v2_truth` sidecar; `> 0` means inside), (c) inside truth is 0 (`label_geometry == 0`, implied by (b)). `label = 0` iff the
held state is known and the rule fails. Rows whose held state is unknown get NO question row (never filled with 0).
`m = 0.05 m` is fixed now, on the scale of the depth thresholds of Q2d/Q2e; it was not tuned on any model output.

**Availability check (done, read-only): the training sets cannot supply (a).** `inside_v2_truth/samples_extra.parquet` columns
are role, raw ids, `label_geometry`, `cavity_margin_m`, `base_aabb_margin_m`, depth-hit counts, `visible`, asset md5s, evaluator,
pose sources, recording versions; no held/grasp column. The stored replay states (`data_relational/inside_v2_states/*.npz`) hold
per-object pose, joint positions and base pose only; `data_relational/FEASIBILITY.md` records that the robot's grasp payload was
deliberately rejected by the state parser. The `held` field exists only in rollout `steps.jsonl` (`rollout_eval/`), which are not
truth-labelled training sets, so it is not used as training data here. **Therefore Q6 has no rows; no label is invented.**
To build it, a replay extraction must add the held-object id per row to the INSIDE states (owner: whoever owns `data_relational/`;
needs a replay/GPU job, which this folder does not submit). Once such a sidecar exists, Q6 joins the builder as a question group
(A2-style training) with no change to the rest of this protocol.

### What is done now for the near-rim concern (geometry only, reporting slice, NOT the Q6 label)
The inside false-alarm rate is reported on a **near-rim slice** of the INSIDE pool: usable Q0 rows with truth 0 and
`-0.05 <= cavity_margin_m <= 0` (any object, held or not; it contains the held-at-rim case but is not the same thing). Report for
A0, A1 (and A2 if run): false-positive rate at each arm's headline inside threshold, per fold with at least 20 such rows and pooled,
next to the false-positive rate on the other truth-0 rows. This is descriptive: it shows whether the question rows change near-rim
false alarms, and cannot show the effect of Q6 itself.

### Fridge case as a referent / visibility test (from RESUME "LATCH MISFIRE DIAGNOSIS")
Expectation written before any result: for a crop whose box contains a different open door (not the target fridge), the target
question `the fridge is open` has truth 0 (fridge joints ~0), and `the fridge is visible in the crop` has its own truth (not assumed
1). Status: **not testable on the truth-labelled sets**: there is no row flag for "another open object inside the crop box", and the
rollout case (`clearing_food_301_0`) has no visibility truth. It is registered as an exploratory check for after the pool refit:
(1) refit the A1/A2 selected config on the whole non-held-out pool (CPU), (2) score the cached rollout-eval features of those frames
with the new question texts (text embeddings only), (3) report the logits of `the fridge is open` and `the fridge is visible`, with
the visibility truth taken from the simulator only if the rollout logs contain it; otherwise reported as unknown and not scored.
This check does not influence selection and is not part of the table.

## ADDENDUM 2 2026-12-01 (written before Q6 rows were built or any A3 fit run; nothing from the main A0/A1 run exists yet: that run
## crashed with 0 finished fits, so no model output of any arm has been read)

### Q6 is now buildable: held-object source found
`data_relational/held_replay/held_state.parquet` (sha256 705fea45…8b5a, built from the raw replay states' assisted-grasp payload, one row
per `inside_v2_truth` sample_id, same f-2 alignment as the labels, `robot_in_row` true on all rows) supplies `item_held`. This replaces
the "NOT built now" status of the Q6 section above; the rule text there stands unchanged and is now applied exactly:
`label = 1` iff `item_held` AND `-0.05 <= cavity_margin_m <= 0` AND `label_geometry == 0`; `label = 0` for every other row (held state is
known for all pool rows, so no row is dropped). Text `the {A} is being held above or at the opening of the {B}`. Q6 rows are built for all
INSIDE pool crops; training/scoring filter = as Q0 (no `not_visible`; Q6 is a visual question and a hidden item cannot be judged held). Held-out
task 85 and test_episode rows are dropped through the existing pool (the builder never sees them).
Pool counts (label/flag arithmetic only, before any model): 572 Q6 positives, 361 on usable crops (tasks 50:116, 54:16, 62:49, 67:49, 70:107,
91:24). Under the fixed >=20 pos/>=20 neg rule, fold 54 is not scored for Q6; fold-level near-rim numbers need >=20 rim rows.
Additions are stored apart (`data/q6_rows.parquet`, `q6_text_emb.pt`, `held_rows.parquet`, `q6_manifest.json`); the existing `data/` files are not
rewritten, and the Q6 rows are appended after the existing question rows so A0/A1/A2 row order is unchanged. **A2 now includes Q6 if present**.

### Arm A3 = Q0 + Q6 (same trainer, same grid, same folds, per-group pos_weight, per-epoch sample min(#aux, #Q0) = all usable Q6 rows)
Purpose: does training the hard-negative question change the inside false-alarm rate on the near-rim slice. The headline stays Q0. Comparison is
paired at the same config against A0 (and against A1 for context); selection per arm stays by the headline macro bacc only.

### Near-rim reporting, final form
Slice = usable Q0 inside rows with truth 0 and `-0.05 <= cavity_margin_m <= 0`. In the pool this slice is almost entirely held-item rows (361 of 363
usable), so it is effectively the "held at the rim" case; it is split by `item_held` only for transparency. Per arm/config: false-alarm rate at that
arm's headline inside threshold (pooled and per fold with >=20 rim rows), and for A3 additionally the Q6 detection quality (bacc/AUROC on scored folds).
Also reported: the headline inside bacc A3 minus A0, so a lower false-alarm rate bought with lost recall is visible (recall on inside=1 rows at the
same threshold is reported next to it). Descriptive; no pre-registered win threshold beyond: "the rim false-alarm rate fell" requires a lower rate
in at least 3 of the scored rim folds AND no macro headline drop above 0.02.
