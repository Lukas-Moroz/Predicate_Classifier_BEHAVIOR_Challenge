# ontop_loto arm R LOTO selection (SMOKE: pipeline proof only)

Pool rows 244 by predicate {'nextto': 80, 'ontop': 82, 'touching': 82}; folds (task_id) [67, 70].
Skipped inputs: {'B': 'image only is invalid with several predicates (PROTOCOL_V3)', 'C': "counterpart query undefined for some predicates (model/common.counterpart_query has only 'open'; cached features have NaN counterparts): {'nextto': False}"}

Selected `A_linear_wd0.0001_ep5`: macro LOTO bal. acc 0.579, macro AUROC 0.457. Tied on primary: 1, after AUROC: 1. Exact-AUROC reading -> `A_linear_wd0.0001_ep5`; single shared threshold -> `A_linear_wd0.0001_ep5`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| nextto | 2 | 0.616 / 0.541 | 0.494 / 0.545 | undefined | 0.482 / 0.412 | 0.500 / 0.468 | 0.500 | +0.122 | 2/2 (need 2) | YES |
| ontop | 2 | 0.598 / 0.489 | 0.500 / 0.597 | undefined | 0.469 / 0.448 | 0.571 / 0.513 | 0.500 | +0.098 | 2/2 (need 2) | YES |
| touching | 2 | 0.525 / 0.342 | 0.613 / 0.602 | undefined | 0.530 / 0.411 | 0.536 / 0.525 | 0.500 | -0.088 | 1/2 (need 2) | no |

## Per fold (balanced accuracy: model vs elapsed)

- nextto: task 67: 0.612 vs 0.520, task 70: 0.619 vs 0.468
- ontop: task 67: 0.512 vs 0.500, task 70: 0.683 vs 0.500
- touching: task 67: 0.536 vs 0.525, task 70: 0.514 vs 0.701

## Top 12 configs

| rank | config | macro bacc | macro AUROC | nextto | ontop | touching | macro bacc (shared thr.) |
|---|---|---|---|---|---|---|---|
| 1 | A_linear_wd0.0001_ep5 | 0.579 | 0.457 | 0.616 | 0.598 | 0.525 | 0.550 |
| 2 | A_linear_wd0.0001_ep20 | 0.549 | 0.431 | 0.559 | 0.588 | 0.500 | 0.514 |
