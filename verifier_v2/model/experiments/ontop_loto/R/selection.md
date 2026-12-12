# ontop_loto arm R LOTO selection

Pool rows 52638 by predicate {'nextto': 17285, 'ontop': 17702, 'touching': 17651}; folds (task_id) [67, 70].
Skipped inputs: {'B': 'image only is invalid with several predicates (PROTOCOL_V3)', 'C': "counterpart query undefined for some predicates (model/common.counterpart_query has only 'open'; cached features have NaN counterparts): {'nextto': False}"}

Selected `A_linear_wd0.01_ep5`: macro LOTO bal. acc 0.591, macro AUROC 0.650. Tied on primary: 4, after AUROC: 2. Exact-AUROC reading -> `A_linear_wd0.01_ep5`; single shared threshold -> `A_linear_wd0.0001_ep5`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| nextto | 2 | 0.649 / 0.701 | 0.561 / 0.553 | undefined | 0.552 / 0.695 | 0.500 / 0.500 | 0.500 | +0.088 | 1/2 (need 2) | no |
| ontop | 2 | 0.570 / 0.631 | 0.500 / 0.469 | undefined | 0.493 / 0.576 | 0.524 / 0.500 | 0.500 | +0.070 | 2/2 (need 2) | YES |
| touching | 2 | 0.554 / 0.619 | 0.491 / 0.460 | undefined | 0.533 / 0.547 | 0.524 / 0.512 | 0.500 | +0.063 | 2/2 (need 2) | YES |

## Per fold (balanced accuracy: model vs elapsed)

- nextto: task 67: 0.521 vs 0.563, task 70: 0.778 vs 0.560
- ontop: task 67: 0.608 vs 0.577, task 70: 0.532 vs 0.423
- touching: task 67: 0.579 vs 0.559, task 70: 0.530 vs 0.423

## Top 12 configs

| rank | config | macro bacc | macro AUROC | nextto | ontop | touching | macro bacc (shared thr.) |
|---|---|---|---|---|---|---|---|
| 1 | A_linear_wd0.01_ep5 | 0.591 | 0.650 | 0.649 | 0.570 | 0.554 | 0.562 |
| 2 | A_linear_wd0.0001_ep5 | 0.591 | 0.650 | 0.647 | 0.570 | 0.554 | 0.562 |
| 3 | A_linear_wd0.01_ep20 | 0.589 | 0.631 | 0.645 | 0.569 | 0.554 | 0.562 |
| 4 | A_linear_wd0.0001_ep20 | 0.589 | 0.631 | 0.645 | 0.569 | 0.554 | 0.562 |
| 5 | A_mlp64_do0.2_wd0.01_ep5 | 0.579 | 0.607 | 0.629 | 0.558 | 0.549 | 0.550 |
| 6 | A_mlp64_do0.2_wd0.0001_ep5 | 0.578 | 0.607 | 0.629 | 0.558 | 0.548 | 0.550 |
| 7 | A_mlp64_do0.5_wd0.01_ep5 | 0.577 | 0.609 | 0.628 | 0.559 | 0.545 | 0.552 |
| 8 | A_mlp64_do0.5_wd0.0001_ep5 | 0.577 | 0.609 | 0.627 | 0.558 | 0.545 | 0.551 |
| 9 | A_mlp256_do0.2_wd0.0001_ep5 | 0.576 | 0.586 | 0.638 | 0.555 | 0.534 | 0.542 |
| 10 | A_mlp256_do0.2_wd0.01_ep5 | 0.575 | 0.585 | 0.637 | 0.554 | 0.533 | 0.542 |
| 11 | A_mlp256_do0.5_wd0.0001_ep5 | 0.572 | 0.586 | 0.633 | 0.548 | 0.535 | 0.546 |
| 12 | A_mlp256_do0.5_wd0.01_ep5 | 0.572 | 0.586 | 0.632 | 0.548 | 0.535 | 0.546 |
