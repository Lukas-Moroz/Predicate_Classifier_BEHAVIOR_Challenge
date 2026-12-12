# Detector crops vs oracle crops, leave-one-task-out (PROTOCOL_V3 exp. 3)

Same model (`A_mlp256_do0.5_wd0.01_ep20`, 3 threads), folds (11 tasks), rows and baselines as `v3_joint`. Only the crop changes: OWLv2 detector instead of the simulator-projected box. Held-out tasks were not evaluated. Design written first: `DESIGN.md`. Numbers: `results.json`, `results_tables.md`.

**Check that the comparison is fair (verified).** Refitting the oracle features on fold 62 reproduced v3_joint's stored logits exactly (max difference 0.0). The oracle numbers below are v3_joint's own, and elapsed-time, phase and majority baselines are unchanged.

## Change per predicate (mean over left-out tasks; thresholds re-chosen per predicate)
| predicate (folds) | oracle crop: bal. acc / AUROC | detector crop: bal. acc / AUROC | change | folds worse | still "visually verified"? |
|---|---|---|---|---|---|
| OPEN (5) | 0.713 / 0.820 | 0.658 / 0.701 | **−0.055 / −0.120** | 2 of 5 | no (was no) |
| INSIDE (6) | 0.687 / 0.672 | 0.688 / 0.732 | +0.002 / +0.061 | 2 of 6 | no (was no) |
| TOGGLED_ON (3) | 0.661 / 0.807 | 0.591 / 0.720 | **−0.070 / −0.087** | 2 of 3 | no (was no) |

Keeping the oracle's threshold instead makes the drop larger for OPEN (0.591) and TOGGLED_ON (0.544); INSIDE stays 0.688.
OPEN's lead over elapsed time (0.606) shrinks from +0.108 to +0.052. TOGGLED_ON falls further behind elapsed time (0.768).

## What drives it (verified numbers; the reasons are interpretation)
- **OPEN:** the big folds break. Task 2 goes 0.816 → 0.512 and task 8 goes 0.604 → 0.492. Tasks 25, 67 and 70 improve slightly (0.852 → 0.924, 0.541 → 0.586, 0.754 → 0.774). Two causes, seen in `sheets/open_task{2,8}.jpg` (`crop_sheet.py`; checked with `sheets/rank_check.py`):
(a) the detector often crops the wrong object (task 8: the dishwasher instead of the upper cabinet; task 2: a TV, wall cabinet or fireplace);
(b) more important for balanced accuracy, the pooled OPEN threshold moves from −5.6 (oracle) to **+2.2** (detector). On tasks 2 and 8, open-target
logits sit far below +2.2 (median −3.2 and −4.0), so nearly every target is called "closed" (open targets right: 4 % and 0 %), even where the
detector found the right cabinet. The model still ranks open above closed there (target AUROC 0.73 on task 2; on task 8 0.61, above the oracle's 0.54).
- **TOGGLED_ON:** task 70 collapses (0.692 → 0.489), 0 loses 0.04, 77 gains 0.04. With 3 folds this is a weak estimate.
- **INSIDE:** no net change. Per-fold changes run from −0.03 to +0.05, so the average hides nothing larger.

## Slice: rows the detector did not find (`no_detection*`, full-frame fallback)
Only INSIDE has a usable number: **141 pool rows (11 positive)**. Accuracy falls 0.81 → 0.50, balanced accuracy 0.73 → 0.56, and 30% of predictions change, against 8% on the 26,096 detected rows. TOGGLED_ON has 1 usable flagged row (the other 44 are in the held-out task), and OPEN has none. Too few rows to call this a trend.

## Slice: instance confusion (proxy defined in DESIGN.md: detected object centre outside the oracle crop; no stored flag exists)
| predicate | confused rows | not confused | bal. acc oracle → detector (confused) | (not confused) |
|---|---|---|---|---|
| OPEN | 10,993 of 55,755 | 44,762 | 0.621 → **0.480** (AUROC 0.72 → 0.30) | 0.711 → 0.673 |
| INSIDE | 2,325 of 26,237 | 23,771 | 0.605 → 0.593 | 0.735 → 0.736 |
| TOGGLED_ON | 714 of 6,639 | 5,924 | 0.581 → 0.547 | 0.665 → 0.647 |

In confused OPEN target rows, accuracy drops 0.55 → 0.30 and AUROC falls below 0.5. That is the signature of reading the wrong cabinet. OPEN also loses on unconfused rows, so confusion is not the whole drop. Distractor rows are all negative, so only accuracy applies. Detector accuracy there is 0.96, because it predicts "closed" more often, which helps overall accuracy but not balanced accuracy.

## Limits
- 3–6 folds per predicate; per-fold changes reach ±0.3, so none of these deltas is significant on its own.
- One seed and one config. The oracle side was not refit except for the fold-62 check.
- The confusion slice uses the oracle's padded closed-state box as reference and is a proxy. The grounding dev sample (`../RESULTS.md`) found small-object oracle boxes are loose, so some "confused" rows may be correct detections.
- TOGGLED_ON `no_detection` has no power. Held-out tasks 11, 85, 89 remain untouched.
