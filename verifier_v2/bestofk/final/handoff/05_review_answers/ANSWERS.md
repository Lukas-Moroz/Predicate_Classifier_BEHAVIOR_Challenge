# Review answers: Best-of-K implementation (2026-12-11)

- **Path abbreviations.** Paths are relative to `verifier_v2/` on KOA unless they start with `final/`
  (= `verifier_v2/bestofk/final/`) or `OG/` (= `BEHAVIOR-1K-lukas-testing/OmniGibson/`).
- **Frozen files untouched.** No file in `final/results`, `final/paper` or `final/scored` was changed. Every new
  number below is **EXPLORATORY** and lives only in `final/review_answers/`.
- **How the new numbers were made.** They come from `final/review_answers/analysis.py`, run as Slurm jobs on the `uh`
  account, `sandbox` partition (jobs 15834269, 15834270, 15834273, 15834274). Each part can be reproduced with:
  `cd final/review_answers && sbatch --export=ALL,PARTS="<part>" analysis.sbatch`
  (this runs `bash py.sh analysis.py --part <part>`; output goes to `analysis_<part>.md`).

---

## Part A

### 1. Crops for two-object atoms
**Rollout crops (what Best-of-K scores)**
- **Box construction.** Each object's **logged world AABB** (axis-aligned, current pose, no padding) is projected
  into the head camera, with near-plane clipping at 5 cm.
  - `rollout_eval/build_tables.py:140`, `rollout_eval/rolllib.py:44-47`, `rolllib.py:56-67`.
- **Crop.** The crop is the **union** of the item box and the container box, using the raw, unclipped boxes
  (`build_tables.py:149-150`). It is then padded by `max(8 px, 25% of the longer side)` and **clipped to the
  720×720 image** (`rolllib.py:70-73`).
- **Visibility.** An atom counts as visible only if all of these hold (`build_tables.py:143-147`):
  - the clipped item box is ≥ 8 px on its shorter side;
  - the clipped container box is ≥ 20 px;
  - both objects are 0.2–8 m deep.
- **Not-visible rows.** They get the full-frame crop and the `not_visible` flag (`build_tables.py:155-157`).
  Visibility is geometric only: depth is not logged, so occlusion is not detected (`build_tables.py:24-25`).
- **Truth-dependent visibility rule.** An `inside` atom with label 1 and a closed articulated container is set to
  not visible (`build_tables.py:151-154`). This rule never fires in the scored data: 0 of 67,462 oracle `inside`
  rows (`final/review_answers/q1_closed_flag.txt`).
- **Objects far apart.** Nothing limits the size of the union. Distant objects give a large crop that is mostly
  background, and a large or near container can make the padded union the whole frame.
  - Example: `qualitative.pdf` panel (e), crop 720×720, `collecting_childrens_toys_304_0` step 28780.
- **Minimum size.** There is no minimum crop size beyond the visibility minimums above and the 8 px padding floor.
- **Resizing.** The crop is passed alone to `SiglipImageProcessor`, which resizes it to **384×384** with bicubic
  resampling (`resample: 3`) **without preserving the aspect ratio**. Normalization is mean 0.5, std 0.5.
  - `rollout_eval/extract_features_jpeg.py:56-65`; snapshot `preprocessor_config.json` (`size` 384×384).

**Training crops (demonstrations)**
- Training crops use the same union-and-padding rule (`data_relational/build_inside.py:273`, `crop_from_raw`) with
  the same 8 px / 20 px minimums.
- The difference: rows that fail the minimums are **not emitted at all** (`build_inside.py:266-272`), and the boxes
  come from **USD mesh bounds**, not logged AABBs (`rolllib.py:9-11`, "documented approximation").
- So training and rollout crops differ slightly in box tightness. The new `inside` labels reuse this builder
  (`data_relational/expand_inside.py:14` imports `build_inside.build_episode`).

### 2. Visibility, occlusion and near-threshold flags during classifier training
- **Rule.** Training uses rows with `usable = label >= 0 AND not near_occluder AND not not_visible`
  (`model/experiments/v3_joint/loto_v3.py:42-43, 190-191`; `model/train.py:29`).
  - Occluded (`near_occluder`) and not-visible rows are **dropped**, not down-weighted.
  - Every other flagged row is kept as an **ordinary example**.
  - The only weighting is the class `pos_weight` in the BCE loss (`loto_v3.py:247, 256`).
- **The deployed head** uses exactly this mask: `fit_plus.py:54` (`pool & usable`).
- **Counts in the deployed classifier's pool** (EXPLORATORY, part `q2`):
  - Pool rows 1,490,382; trained-on rows 1,263,233, which equals `classifier.json` `train_rows`.
  - Labels in the pool: −1: 233; 0: 1,083,485; 1: 406,664.

  | flag | pool rows | kept | dropped |
  |---|---|---|---|
  | near_occluder | 126,816 | 0 | 126,816 |
  | not_visible | 119,670 | 0 | 119,670 |
  | near_threshold | 8,177 | 8,035 | 142 |
  | near_threshold_strict | 7,457 | 7,391 | 66 |
  | boundary_uncertain (`inside`, \|margin\| < 5 mm) | 5,209 | 3,532 | 1,677 |
  | offset_ambiguous | 17,063 | 16,759 | 304 |
  | crop_clipped | 670,393 | 616,659 | 53,734 |
  | partly_occluded | 84,469 | 34,058 | 50,411 |

  Near-threshold rows are kept with their simulator label. Their small "dropped" counts are rows that also carry
  `not_visible` or `near_occluder`, or have label −1. `boundary_uncertain` rows with label −1 are relabelled from
  the cavity margin (`loto_v3.py:151-154`).

### 3. Why state row f−2 labels camera frame f
- **Empirical finding.** The offset was measured, not derived:
  - `data/scripts/check_offset.py:1-9` correlates whole-image frame differences with base ego-motion, and ROI
    differences with joint motion, for lags k = −5…+5.
  - The correlation peaks at **k = −2 in 8/8 episodes and for every articulated target**
    (`data/DATA_REPORT.md:87-93`; evidence in `data/evidence/offset_check_task*.jsonl`, e.g. task 2 episode 400:
    base corr 0.606 at −2 vs 0.597 at −1; door 0.427 vs 0.377).
  - The constant is `data/scripts/common.py:19` (`STATE_OFFSET = -2`) and `data_relational/build_inside.py:29`.
  - The peaks are shallow (−2 vs −1 differ by 0.005–0.03), so rows whose label changes within f−3…f−1 are flagged
    `offset_ambiguous` (`DATA_REPORT.md:96-97`).
- **Cause** (logging lag vs render lag): **not found.** No comment, commit message or analysis states the mechanism;
  only the measurement exists.

### 4. Start call and end rules
**Start call**
- Satisfied iff a strict majority of the atom's visible frames among the first 10 saved frames is satisfied
  (`final/code/score_bok.py:8, 111`).
- With **no visible frame among the first 10, `maj([])` returns False, so the atom is "not satisfied" at the start**
  (`score_bok.py:56-57`).
- Ties count as not satisfied (`score_bok.py:12, 57`).
- This default applies to almost every atom (EXPLORATORY, part `q5`; primary episodes, atoms with no visible frame
  in the first 10):

  | task | atoms with none visible |
  |---|---|
  | lunch box | 333/360 |
  | toys | 279/360 |
  | trash | 174/180 |
  | sorting | 1167/1170 |
  | collecting | 420/420 |
  | radio | 39/60 |

  So in practice the estimate's "false at the start" condition rarely bites: the estimated credit is close to the
  end-call share.

**Proposed end rule**
- `end_proposed = end_lastvis OR (final frame visible AND satisfied on it)`, where `end_lastvis` is a strict
  majority over the atom's last 10 visible frames anywhere in the episode (`score_bok.py:10-11, 113-114`).
- The windows are built in `bestofk/score/build_bok_tables.py:78-84`.

**Never-visible atoms**
- Both windows are empty and the final frame is not visible, so the end call is False ("not satisfied").
- Counts: lunch box 49/360, toys 76, trash 27, sorting 178, collecting 83, radio 0 (part `q5`).

### 5. Negated atoms (`not open(fridge)`)
- **Polarity.** A goal atom under `not` gets polarity 0 (`score_bok.py:35-53, 102`).
- **Scoring.** Per frame, `sat = (call == polarity) AND visible` (`score_bok.py:103`). So `not open(fridge)` is
  satisfied when the classifier calls the fridge **not** open (logit < `open` threshold). It is the same `open`
  prediction, with its sense flipped.
- **Truth.** `truth_end = (label == polarity)` (`score_bok.py:110`).
- **Eq. (1).** The negated atom is treated like any other atom: credit if not satisfied at the start and satisfied
  at the end, or 1.0 if every option atom is satisfied at the end (`score_bok.py:128`; `goalopts.py:88`).
  Option keys drop the `not`; polarity is applied upstream (`goalopts.py:8, 28`).
- **Image-free controls.** For **non-`inside` atoms (fridge `open`, radio `toggled_on`) the controls output the
  classifier's own call**; only `inside` atoms are replaced.
  - `final/code/controls.py:56-61` and docstring line 7.
  - The detector controls do the same (`score_bok_det.py:142-143`).
- **True at reset.** Yes. `open(fridge)` is 0 on the first saved frame in **60/60** primary lunch-box episodes
  (part `q5`), so `not open(fridge)` is true at reset.
  - The evaluator credits only atoms with `not initially_true` (`OG/omnigibson/metrics/task_metric.py:22-25, 40`),
    so this atom **can never earn true-q credit**.
  - `final/results/CHECKS.md` records the same thing.
- **But the estimate can credit it.** The start call is "satisfied" in only 27/60 episodes, and the end call in
  13/60. The fridge atom therefore adds estimate-only credit in some episodes: noise that true q never has.
- **End state.** At the end, the fridge is closed (atom true) in 35/60 episodes and left open in 25/60.

### 6. Classifier: shared head, training set, checkpoints, prompts
- **One shared MLP for all predicates.** A single head is trained jointly on 8 predicates (frozen, inside, nextto,
  ontop, open, toggled_on, touching, under; `bestofk/classifier_plus_so400m/classifier.json`
  `rows_by_predicate`).
  - The predicate enters only through the text embedding.
  - Input A = `[img, txt, img⊙txt]` with L2-normalized SigLIP embeddings (`model/train.py:37-40`).
  - Head: Linear(3d → 256) → ReLU → Dropout → Linear(256 → 1) (`train.py:43-46`).
  - Training: AdamW, lr 1e-3, batch 256, seed 0, class-weighted BCE (`loto_v3.py:44, 230-257`).
- **Configuration per encoder.** Each was selected by its own 32-task strict LOTO run (`fit_plus.py:46`):
  - so400m: `A_mlp256_do0.2_wd0.01_ep20`.
  - base: **`A_mlp256_do0.5_wd0.0001_ep20`** (`bestofk/classifier_plus_base/classifier.json`).
  - **The base row is not the same head configuration as so400m.** The report text should say "each encoder's
    configuration was selected by its own LOTO run".
- **Deployed head.** It was refit on **every usable pool row of all 56 tasks** (1,263,233 rows; `fit_plus.py:100-107`;
  `classifier.json` `tasks` lists 56 task ids).
  - **Thresholds** come from pooled out-of-task predictions over **10 task-grouped folds**: tasks shuffled with seed
    0, round-robin (`fit_plus.py:55-58, 62-81`), then the max balanced accuracy per predicate (`fit_plus.py:84-94`;
    `classifier_plus_so400m/thresholds.json`).
- **Checkpoints:**
  - so400m: `google/siglip-so400m-patch14-384`, revision `9fdffc58afc957d1a03a25b10dba0329ab15c2a3`; 384 px input,
    patch 14, embed dim 1152, text max length 64 (`model/experiments/spatial/encoders/so400m/ENCODER.json`).
  - base: `google/siglip-base-patch16-384`, revision `41aec1c83b32e0a6fca20ad88ba058aa5b5ea394`; 384 px, patch 16
    (`encoder/env.sh:32-33`).
  - Image features: `SiglipModel.get_image_features` (attention-pooled, pre-normalization; features.json `encoder`).
- **Text prompts** (rollouts; `bestofk/score/build_bok_tables.py:50-57`):
  - `the {item} is inside the {container}`
  - `the {object} is open`
  - `the {object} is turned on`
  - Category names have `_` replaced by a space and pass through a small rename map (cabinet and sink variants;
    `rollout_eval/rolllib.py:88-89`). This matches the training tables, as checked in `build_bok_tables.py:4-6`.
  - Instance numbers never enter the text. `the teddy bear is inside the bookcase` is identical for bookcase_1 and
    bookcase_2 (see Q9).
  - Minor: some training queries keep underscores (e.g. `the apple_pie is frozen`, features.json `query_texts`).
    These are `frozen` only, which is not used in Best-of-K.

### 7. OWLv2
- **Checkpoint.** `google/owlv2-base-patch16-ensemble`, revision `cfd3195ba4ea9592eec887ded089f4c08eff231d`
  (`grounding/env.sh:26-27`).
- **Setting.** τ = 0.01 with pair rule `top1`, selected on the grounding dev sample (macro crop IoU 0.528;
  `grounding/dev_sample/eval/summary.json` `selected`; used by `rollout_eval/make_detector_table.py:30-31`).
- **Prompts.** The nouns parsed from each atom's query text (`make_detector_table.py:40`;
  `grounding/gcommon.py:37-46`; detector prompts = every query noun, `rollout_eval/detect_jpeg.py:7-8`).
  Per task (part `q7`):

  | task | nouns |
  |---|---|
  | lunch box | club sandwich, half apple, chocolate chip cookie, bottle of tea, packing box, fridge |
  | toys | board game, jigsaw puzzle, tennis ball, toy box |
  | trash | can of soda, trash can |
  | sorting | bok choy, broccoli, leek, sweet corn, vidalia onion, mixing bowl |
  | collecting | board game, dice, teddy bear, toy train, bookcase |
  | radio | radio |

- **Box choice.** Per noun, the **single highest-scoring box with score ≥ τ** (`grounding/croprule.py:17-23, 29-37`,
  `top1`). It is not per instance: identical instances share one box per frame (`final/code/score_bok_det.py:19`).
- **Crop.** The union of the item and container boxes with the same padding rule as the oracle crops
  (`croprule.py:50-53`; `gcommon.py:49-56`).
- **Visible.** "Detector-visible" means no `no_detection*` / `detector_missing` flag (`score_bok_det.py:37, 53`).
  A missing item or container sets `no_detection_item` / `no_detection_container` (`croprule.py:39-42`), so
  **both nouns must have a box ≥ τ.**
- **Frames.** The detector variant uses a coarser frame set than the oracle: every 9th saved head frame, plus the
  first 10, the last 30 and the final frame (`score_bok_det.py:3-4`).
- **Detector-visible vs geometrically visible frame rates** (from the frozen `detsel_*/manifest.json`, written by
  `score_bok_det.py:78-79`; frames of the detector frame table):

  | task | detector-visible, τ = 0.01 | detector-visible, τ = 0.3 | oracle-visible |
  |---|---|---|---|
  | lunch box | 0.785 / 0.948 | 0.026 / 0.001 | 0.241 / 0.049 |
  | toys | 0.953–0.955 | 0.23–0.25 | 0.20–0.21 |
  | trash | 0.891 | **0.001** | 0.432 |
  | sorting | 0.885 | 0.097 | 0.232 |
  | collecting | 0.995 | 0.030 | 0.121 |
  | radio | 0.996 | 0.103 | 0.865 |

  Pairs are batch 1 / batch 2. These replace the "79–100% vs 21–87%" figures in `ONE_PAGER.md`. At τ = 0.3, trash
  cans are almost never detected, which is why trash stays at 0.

### 8. The score q
- **Evaluator code** (`OG/omnigibson/metrics/task_metric.py:35-45`; initial states at lines 22-25):
  ```python
  if env.task.success:
      final_q_score = 1.0
  else:
      final_q_score = max(
          sum(int(not initially_true and pred.evaluate(env.task._evaluate_predicate))
              for pred, initially_true in zip(option, option_previous_state)) / len(option)
          for option, option_previous_state in zip(env.task.ground_goal_state_options, self.initial_predicate_states))
  ```
- **`goalopts.py` reproduces this.** Its formula is the same (`final/code/goalopts.py:1-2`; per-option logic at
  lines 79-91), and the rebuilt options reproduce the evaluator q on all 60 multi-option episodes (`CHECKS.md`).
  The ground truth used everywhere is the evaluator's own `q_score.final` from the rollout JSON
  (`score_bok.py:120-123`).
- **Differences from "satisfied goal predicates / total":**
  1. Only atoms **false at reset and true at the end** count. An atom true from the start earns nothing, e.g.
     `not open(fridge)`, so lunch box's maximum non-success q is 5/6.
  2. q is the **maximum over ground options** (27 for sorting, 2 for collecting).
  3. q = 1 on success.
- **The estimate.** It has the same form, but "false at reset" is judged by the classifier's **start call**, not by
  truth (`score_bok.py:14, 128`; `goalopts.py:4-5`). It defaults to "false" when nothing is visible early (Q4).

### 9. Lunch-box atoms; per-atom recall and specificity (EXPLORATORY)
Command: `sbatch --export=ALL,PARTS=q9 analysis.sbatch`, giving `analysis_q9.md`.
Input: `final/scored/oracle_*_so400m/atoms.parquet`; primary episodes, proposed rule.

**Lunch box: the 6 goal atoms over 60 primary episodes**

| atom | final frame visible | visible at all | true at end | recall | specificity |
|---|---|---|---|---|---|
| inside(club_sandwich, packing_box) | 12 | 60 | 26 | 0.96 | 0.71 |
| inside(half_apple_1, packing_box) | 10 | 54 | 24 | 0.92 | 0.81 |
| inside(half_apple_2, packing_box) | 10 | 53 | 24 | 0.92 | 0.89 |
| inside(chocolate_chip_cookie, packing_box) | 13 | 54 | 15 | 0.93 | 0.82 |
| inside(bottle_of_tea, packing_box) | 6 | 42 | 8 | 0.50 | 0.87 |
| not open(electric_refrigerator) | 20 | 48 | 35 | **0.37** | 1.00 |

- **Why lunch box's recall is low (0.76 overall):** the five `inside` atoms have recall 0.92–0.96, except tea at
  0.50.
- The low overall value comes mainly from `not open(fridge)`: 13 of 35 closed fridges are recognized. That atom
  earns no true-q credit anyway (Q5).

**Collecting toys: 14 scored atoms**
The atoms are 7 items × 2 bookcases; every item that ends up shelved is in bookcase_1.

- **Atoms naming bookcase_1:** specificity 0.50–0.94.
- **Atoms naming bookcase_2:** never true at the end, but with specificity as low as
  - 0.27 for the teddy (22 false positives / 30);
  - 0.43–0.47 for the second teddy and the dice;
  - 0.87–0.90 for the board games and train.
- **Why collecting's specificity is low (0.69):**
  - Most false positives say an item is in the **other** bookcase.
  - The query text is identical for both bookcases (Q6), so the classifier cannot tell the instances apart.
  - Union crops with a large, close bookcase can cover most of the frame (Q1).
  - Because q takes the max over options and the correct bookcase is also called, these false positives inflate
    atom-level errors more than selection.

---

## Part B (all EXPLORATORY; files in `final/review_answers/`)

### 10. Detector crops at τ = 0.3: end-of-episode atom calls
Command: part `q10`. Input: `final/scored/det_detsel_*_tau0.3_so400m/atoms.parquet`; primary episodes, proposed
rule. The τ = 0.01 column reproduces `tables/atoms.tex` exactly.

| Task | N | Acc. | Recall | Spec. | (τ = 0.01 acc., check) |
|---|---|---|---|---|---|
| Lunch box | 360 | 0.77 | 0.39 | 0.99 | 0.53 |
| Toys | 360 | 0.70 | 0.73 | 0.69 | 0.56 |
| Trash | 180 | 0.81 | 0.07 | 0.95 | 0.47 |
| Sorting veg. | 1170 | 0.87 | 0.20 | 0.93 | 0.75 |
| Collecting toys | 420 | 0.62 | 0.97 | 0.51 | 0.49 |
| Radio | 60 | 0.70 | 0.00 | 1.00 | 0.68 |

At τ = 0.3, accuracy rises mostly through specificity: atoms are seldom detector-visible, so they are called
unsatisfied.

### 11. τ = 0.3 detector controls with 95% CIs
File: `q11_tau03_controls.csv`, parsed from frozen `final/results/DET_tau0.3_so400m.csv` (rows
`q_amended_proposed`, `__detvis`, `__detgeom`). † = interval includes 0.

| Task | Classifier | Both detected | Det.-box geometry |
|---|---|---|---|
| Lunch box | +0.115 [+0.064, +0.172] | +0.121 [+0.072, +0.175] | +0.089 [+0.033, +0.150] |
| Toys | +0.144 [+0.074, +0.226] | +0.057 [+0.008, +0.122] | +0.111 [+0.035, +0.201] |
| Trash | +0.006 [−0.033, +0.050]† | +0.000 [−0.039, +0.044]† | +0.006 [−0.033, +0.050]† |
| Sorting veg. | +0.064 [+0.013, +0.118] | +0.045 [−0.024, +0.132]† | +0.036 [−0.005, +0.082]† |
| Collecting toys | +0.131 [+0.067, +0.193] | +0.074 [+0.014, +0.136] | +0.131 [+0.069, +0.195] |
| Radio | 0 † | 0 † | 0 † (unary atom: the controls keep the classifier call) |

### 12. Random arm's best-pick rate (K = 3, primary episodes)
Command: part `q12`. The random rate per scene is the share of its 3 attempts that have the scene's maximum q.

| Task | Random | Classifier |
|---|---|---|
| Lunch box | 0.52 | 0.74 |
| Toys | 0.52 | 0.85 |
| Trash | 0.67 | 1.00 |
| Sorting veg. | 0.47 | 0.90 |
| Collecting toys | 0.43 | 0.85 |
| Radio | **0.75** | 0.75 |

Radio's 75% equals chance, because 10 of 20 scenes tie.

### 13. Atom counts N for the atom table (primary episodes)
| | Lunch | Toys | Trash | Sorting | Collecting | Radio |
|---|---|---|---|---|---|---|
| N, simulator crops | 360 | 360 | 180 | 1170 | 420 | 60 |
| positives (true at end) | 132 | 105 | 29 | 90 | 102 | 18 |
| N, detector τ = 0.01 | 360 | 360 | 180 | 1170 | 420 | 60 |

- Collecting counts both bookcases' atoms (7 items × 2), so 14 per episode.
- Sorting counts 13 items × 3 bowls = 39 per episode. These are all scored atoms, not one option's atoms.

### 14. K-curve with bootstrap bands
Files: `kcurve_v2.pdf`, `kcurve_v2.csv`; command: part `q14`.

- **Layout.**
  - Top row: the three arms with 95% bootstrap bands over scenes.
  - Bottom row: the **paired** Classifier − Random with its 95% band.
  - Five tasks: lunch box and trash to K = 4; toys, sorting and collecting to K = 3.
- **Consistency.** The arm means match the frozen `KCURVE_so400m.csv` to within 1e−16. The bands use a fresh
  bootstrap (seed 0, separate draws per arm), so the difference intervals can differ from the frozen CSV in the
  third decimal (e.g. lunch box K = 4: [+0.065, +0.190] here vs [+0.065, +0.192] frozen).
- **Why both rows.** The per-arm bands overlap heavily because scenes differ in absolute q. The paired band is the
  one that shows the effect.

### 15. Qualitative figure
Files: `qualitative.pdf`, with full provenance (image path, crop box, simulator label, logit, call) in
`qualitative_provenance.json`; command: part `q15`. Panels:

| panel | episode, step | what it shows |
|---|---|---|
| (a) | `preparing_lunch_box_att3/preparing_lunch_box_303_0`, step 12368 (final) | Simulator crop of `inside(half_apple_2, packing_box)`; true, logit 3.37, called true. Crop chosen at about 250 px. |
| (b) | `turning_on_radio_sel1/turning_on_radio_306_0`, step 1445 (final) | Radio on (label 1), logit 1.33, called **off**. |
| (c) | `preparing_lunch_box_att2/preparing_lunch_box_309_0`, step 1 | OWLv2 τ = 0.01 crop for `inside(half_apple_1, packing_box)`. Both nouns "detected" while the oracle marks the atom not visible. |
| (d) | `picking_up_trash_sel1/picking_up_trash_301_0`, step 7875 | One detector crop shared by cans 1–3. Labels 0/1/1, identical logit 4.646, all called inside. |
| (e) | `collecting_childrens_toys_att1/collecting_childrens_toys_304_0`, step 28780 (final) | `inside(board_game_1, bookcase_1)`: label 0, called inside. The union crop is the full 720×720 frame. |

No Phase 1 contact-sheet images were needed. All panels are cropped directly from the logged rollout JPEGs.

---

## Corrections this review implies for the report
1. **Base encoder configuration.** The base classifier's head configuration is `A_mlp256_do0.5_wd0.0001_ep20`, not
   so400m's `A_mlp256_do0.2_wd0.01_ep20` (Q6).
2. **Shared head.** The classifier is one head shared by 8 predicates, not 3 (Q6).
3. **The estimate's start condition** is almost always the default "not satisfied". The estimate is therefore close
   to the end-call share (Q4).
4. **`not open(fridge)`** can never earn true-q credit but can earn estimated credit (Q5).
5. **Detector visibility rates.** Use the manifest rates in Q7 instead of the one-pager's 79–100% / 21–87%.
