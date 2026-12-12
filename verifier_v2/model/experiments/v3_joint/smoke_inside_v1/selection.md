# v3_joint LOTO selection (SMOKE: pipeline proof only)

Pool rows 68973 by predicate {'inside': 6579, 'open': 55755, 'toggled_on': 6639}; folds (task_id) [0, 2, 8, 25, 67, 70, 77].
Skipped inputs: {'B': 'image only is invalid with several predicates (PROTOCOL_V3)', 'C': "counterpart query undefined for some predicates (model/common.counterpart_query has only 'open'; cached features have NaN counterparts): {'open': True, 'inside': False, 'toggled_on': False}"}

Selected `A_linear_wd0.0001_ep20`: macro LOTO bal. acc 0.596, macro AUROC 0.603. Tied on primary: 1, after AUROC: 1. Exact-AUROC reading -> `A_linear_wd0.0001_ep20`; single shared threshold -> `A_linear_wd0.0001_ep20`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| inside | 2 | 0.531 / 0.432 | 0.930 / 0.949 | undefined | 0.640 / 0.827 | 0.799 / 0.879 | 0.500 | -0.399 | 0/2 (need 2) | no |
| open | 5 | 0.695 / 0.796 | 0.606 / 0.615 | 0.517 / 0.700 | 0.556 / 0.570 | 0.641 / 0.665 | 0.500 | +0.089 | 4/5 (need 4) | YES |
| toggled_on | 3 | 0.562 / 0.580 | 0.768 / 0.829 | undefined | 0.530 / 0.673 | 0.785 / 0.762 | 0.500 | -0.206 | 0/3 (need 3) | no |

## Per fold (balanced accuracy: model vs elapsed)

- inside: task 67: 0.710 vs 0.965, task 70: 0.351 vs 0.895
- open: task 2: 0.770 vs 0.577, task 8: 0.752 vs 0.637, task 25: 0.811 vs 0.585, task 67: 0.530 vs 0.685, task 70: 0.610 vs 0.544
- toggled_on: task 0: 0.598 vs 0.708, task 70: 0.455 vs 0.782, task 77: 0.632 vs 0.814

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | open | toggled_on | macro bacc (shared thr.) |
|---|---|---|---|---|---|---|---|
| 1 | A_linear_wd0.0001_ep20 | 0.596 | 0.603 | 0.531 | 0.695 | 0.562 | 0.566 |
| 2 | A_linear_wd0.0001_ep5 | 0.590 | 0.576 | 0.500 | 0.708 | 0.560 | 0.549 |
