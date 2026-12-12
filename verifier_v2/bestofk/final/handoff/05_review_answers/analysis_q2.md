# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.

## Q2 training-pool flags
pool rows 1490382, usable (trained on) 1263233, classifier.json train_rows 1263233; label counts in pool {-1: 233, 0: 1083485, 1: 406664}

| flag | pool_rows | kept_in_training | dropped |
|---|---|---|---|
| crop_clipped | 670393 | 616659 | 53734 |
| near_occluder | 126816 | 0 | 126816 |
| not_visible | 119670 | 0 | 119670 |
| relabeled_truth | 94855 | 4412 | 90443 |
| partly_occluded | 84469 | 34058 | 50411 |
| offset_ambiguous | 17063 | 16759 | 304 |
| flicker | 11954 | 11700 | 254 |
| near_threshold | 8177 | 8035 | 142 |
| limit_sensitive | 7457 | 7391 | 66 |
| near_threshold_strict | 7457 | 7391 | 66 |
| boundary_uncertain | 5209 | 3532 | 1677 |
| transition_window | 4376 | 4376 | 0 |
| conflicting_referent | 2148 | 1839 | 309 |
| offset_uncertain | 1992 | 1319 | 673 |
| near_toggle_transition | 687 | 687 | 0 |
| relabeled_hard | 9 | 9 | 0 |

