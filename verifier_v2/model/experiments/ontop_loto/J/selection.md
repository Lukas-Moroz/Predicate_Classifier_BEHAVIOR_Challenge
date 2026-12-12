# ontop_loto arm J LOTO selection

Pool rows 141269 by predicate {'inside': 26237, 'nextto': 17285, 'ontop': 17702, 'open': 55755, 'toggled_on': 6639, 'touching': 17651}; folds (task_id) [0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91].
Skipped inputs: {'B': 'image only is invalid with several predicates (PROTOCOL_V3)', 'C': "counterpart query undefined for some predicates (model/common.counterpart_query has only 'open'; cached features have NaN counterparts): {'open': True, 'inside': False, 'toggled_on': False, 'nextto': False}"}

Selected `A_mlp256_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.579, macro AUROC 0.606. Tied on primary: 1, after AUROC: 1. Exact-AUROC reading -> `A_mlp256_do0.5_wd0.01_ep20`; single shared threshold -> `A_mlp256_do0.5_wd0.01_ep5`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| inside | 6 | 0.703 / 0.757 | 0.724 / 0.745 | undefined | 0.686 / 0.742 | 0.689 / 0.677 | 0.500 | -0.021 | 3/6 (need 5) | no |
| nextto | 2 | 0.490 / 0.453 | 0.561 / 0.553 | undefined | 0.552 / 0.695 | 0.500 / 0.500 | 0.500 | -0.072 | 0/2 (need 2) | no |
| ontop | 2 | 0.496 / 0.428 | 0.500 / 0.469 | undefined | 0.493 / 0.576 | 0.524 / 0.500 | 0.500 | -0.004 | 1/2 (need 2) | no |
| open | 5 | 0.703 / 0.816 | 0.606 / 0.615 | 0.517 / 0.700 | 0.556 / 0.570 | 0.641 / 0.665 | 0.500 | +0.097 | 3/5 (need 4) | no |
| toggled_on | 3 | 0.584 / 0.750 | 0.768 / 0.829 | undefined | 0.530 / 0.673 | 0.785 / 0.762 | 0.500 | -0.184 | 1/3 (need 3) | no |
| touching | 2 | 0.496 / 0.435 | 0.491 / 0.460 | undefined | 0.533 / 0.547 | 0.524 / 0.512 | 0.500 | +0.005 | 1/2 (need 2) | no |

## Per fold (balanced accuracy: model vs elapsed)

- inside: task 50: 0.722 vs 0.624, task 54: 0.781 vs 0.549, task 62: 0.614 vs 0.694, task 67: 0.928 vs 0.942, task 70: 0.405 vs 0.810, task 91: 0.766 vs 0.727
- nextto: task 67: 0.510 vs 0.563, task 70: 0.469 vs 0.560
- ontop: task 67: 0.495 vs 0.577, task 70: 0.497 vs 0.423
- open: task 2: 0.831 vs 0.577, task 8: 0.620 vs 0.637, task 25: 0.812 vs 0.585, task 67: 0.508 vs 0.685, task 70: 0.742 vs 0.544
- toggled_on: task 0: 0.751 vs 0.708, task 70: 0.486 vs 0.782, task 77: 0.514 vs 0.814
- touching: task 67: 0.495 vs 0.559, task 70: 0.498 vs 0.423

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | nextto | ontop | open | toggled_on | touching | macro bacc (shared thr.) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A_mlp256_do0.5_wd0.01_ep20 | 0.579 | 0.606 | 0.703 | 0.490 | 0.496 | 0.703 | 0.584 | 0.496 | 0.554 |
| 2 | A_mlp256_do0.5_wd0.01_ep5 | 0.566 | 0.604 | 0.688 | 0.471 | 0.502 | 0.689 | 0.540 | 0.504 | 0.558 |
