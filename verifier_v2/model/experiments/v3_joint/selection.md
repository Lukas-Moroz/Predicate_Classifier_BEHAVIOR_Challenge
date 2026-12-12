# v3_joint LOTO selection

Pool rows 88631 by predicate {'inside': 26237, 'open': 55755, 'toggled_on': 6639}; folds (task_id) [0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91].
Skipped inputs: {'B': 'image only is invalid with several predicates (PROTOCOL_V3)', 'C': "counterpart query undefined for some predicates (model/common.counterpart_query has only 'open'; cached features have NaN counterparts): {'open': True, 'inside': False, 'toggled_on': False}"}

Selected `A_mlp256_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.687, macro AUROC 0.766. Tied on primary: 2, after AUROC: 2. Exact-AUROC reading -> `A_mlp256_do0.5_wd0.0001_ep20`; single shared threshold -> `A_mlp64_do0.5_wd0.01_ep20`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| inside | 6 | 0.687 / 0.672 | 0.724 / 0.745 | undefined | 0.686 / 0.742 | 0.689 / 0.677 | 0.500 | -0.038 | 4/6 (need 5) | no |
| open | 5 | 0.713 / 0.820 | 0.606 / 0.615 | 0.517 / 0.700 | 0.556 / 0.570 | 0.641 / 0.665 | 0.500 | +0.108 | 3/5 (need 4) | no |
| toggled_on | 3 | 0.661 / 0.807 | 0.768 / 0.829 | undefined | 0.530 / 0.673 | 0.785 / 0.762 | 0.500 | -0.107 | 1/3 (need 3) | no |

## Per fold (balanced accuracy: model vs elapsed)

- inside: task 50: 0.729 vs 0.624, task 54: 0.764 vs 0.549, task 62: 0.488 vs 0.694, task 67: 0.953 vs 0.942, task 70: 0.413 vs 0.810, task 91: 0.774 vs 0.727
- open: task 2: 0.816 vs 0.577, task 8: 0.604 vs 0.637, task 25: 0.852 vs 0.585, task 67: 0.541 vs 0.685, task 70: 0.754 vs 0.544
- toggled_on: task 0: 0.763 vs 0.708, task 70: 0.692 vs 0.782, task 77: 0.528 vs 0.814

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | open | toggled_on | macro bacc (shared thr.) |
|---|---|---|---|---|---|---|---|
| 1 | A_mlp256_do0.5_wd0.01_ep20 | 0.687 | 0.766 | 0.687 | 0.713 | 0.661 | 0.630 |
| 2 | A_mlp256_do0.5_wd0.0001_ep20 | 0.687 | 0.766 | 0.689 | 0.707 | 0.665 | 0.629 |
| 3 | A_mlp64_do0.5_wd0.0001_ep20 | 0.681 | 0.766 | 0.688 | 0.699 | 0.657 | 0.641 |
| 4 | A_mlp64_do0.5_wd0.01_ep20 | 0.678 | 0.767 | 0.686 | 0.701 | 0.647 | 0.643 |
| 5 | A_mlp256_do0.2_wd0.0001_ep20 | 0.674 | 0.748 | 0.687 | 0.696 | 0.640 | 0.621 |
| 6 | A_mlp256_do0.2_wd0.01_ep20 | 0.674 | 0.750 | 0.688 | 0.698 | 0.637 | 0.619 |
| 7 | A_mlp64_do0.2_wd0.01_ep20 | 0.674 | 0.756 | 0.687 | 0.720 | 0.614 | 0.634 |
| 8 | A_mlp64_do0.2_wd0.0001_ep20 | 0.671 | 0.756 | 0.690 | 0.720 | 0.602 | 0.640 |
| 9 | A_mlp256_do0.5_wd0.01_ep5 | 0.665 | 0.753 | 0.674 | 0.698 | 0.622 | 0.626 |
| 10 | A_mlp256_do0.5_wd0.0001_ep5 | 0.665 | 0.754 | 0.674 | 0.695 | 0.625 | 0.628 |
| 11 | A_mlp256_do0.2_wd0.0001_ep5 | 0.664 | 0.747 | 0.672 | 0.709 | 0.612 | 0.634 |
| 12 | A_mlp256_do0.2_wd0.01_ep5 | 0.664 | 0.746 | 0.671 | 0.708 | 0.612 | 0.633 |
