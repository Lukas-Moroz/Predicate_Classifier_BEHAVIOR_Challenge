# open_v2_so400m LOTO selection (so400m encoder)

Pool rows 248011 by predicate {'open': 248011}; folds (task_id) [2, 3, 8, 12, 17, 24, 25, 40, 41, 43, 45, 46, 47, 48, 49, 50, 51, 62, 64, 67, 70, 72, 91, 95].
Skipped inputs: {}

Selected `A_mlp256_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.884, macro AUROC 0.944. Tied on primary: 3, after AUROC: 3. Exact-AUROC reading -> `C_mlp256_do0.5_wd0.01_ep20`; single shared threshold -> `A_mlp256_do0.5_wd0.01_ep20`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| open | 24 | 0.884 / 0.944 | 0.576 / 0.562 | 0.673 / 0.713 | 0.692 / 0.792 | 0.661 / 0.665 | 0.500 | +0.308 | 23/24 (need 20) | YES |

## Per fold (balanced accuracy: model vs elapsed)

- open: task 2: 0.695 vs 0.618, task 3: 0.945 vs 0.623, task 8: 0.498 vs 0.662, task 12: 0.904 vs 0.473, task 17: 0.932 vs 0.605, task 24: 0.876 vs 0.535, task 25: 0.968 vs 0.508, task 40: 0.952 vs 0.472, task 41: 0.976 vs 0.620, task 43: 0.912 vs 0.565, task 45: 0.814 vs 0.593, task 46: 0.944 vs 0.676, task 47: 0.931 vs 0.613, task 48: 0.891 vs 0.548, task 49: 0.952 vs 0.657, task 50: 0.929 vs 0.550, task 51: 0.986 vs 0.567, task 62: 0.965 vs 0.659, task 64: 0.969 vs 0.673, task 67: 0.734 vs 0.648, task 70: 0.961 vs 0.548, task 72: 0.773 vs 0.475, task 91: 0.823 vs 0.447, task 95: 0.883 vs 0.490

## Top 12 configs

| rank | config | macro bacc | macro AUROC | open | macro bacc (shared thr.) |
|---|---|---|---|---|---|
| 1 | A_mlp256_do0.5_wd0.01_ep20 | 0.884 | 0.944 | 0.884 | 0.884 |
| 2 | A_mlp256_do0.5_wd0.0001_ep20 | 0.884 | 0.940 | 0.884 | 0.884 |
| 3 | C_mlp256_do0.5_wd0.01_ep20 | 0.883 | 0.944 | 0.883 | 0.883 |
| 4 | A_mlp64_do0.5_wd0.01_ep20 | 0.878 | 0.938 | 0.878 | 0.878 |
| 5 | C_mlp256_do0.5_wd0.01_ep5 | 0.875 | 0.943 | 0.875 | 0.875 |
| 6 | A_mlp256_do0.5_wd0.0001_ep5 | 0.871 | 0.941 | 0.871 | 0.871 |
| 7 | A_mlp256_do0.5_wd0.01_ep5 | 0.870 | 0.941 | 0.870 | 0.870 |
| 8 | A_mlp64_do0.5_wd0.01_ep5 | 0.870 | 0.943 | 0.870 | 0.870 |
| 9 | B_mlp256_do0.5_wd0.01_ep20 | 0.856 | 0.932 | 0.856 | 0.856 |
| 10 | B_mlp256_do0.5_wd0.01_ep5 | 0.852 | 0.927 | 0.852 | 0.852 |
| 11 | A_linear_wd0.01_ep20 | 0.843 | 0.923 | 0.843 | 0.843 |
| 12 | B_linear_wd0.0001_ep20 | 0.833 | 0.900 | 0.833 | 0.833 |
