# open_v2_loto LOTO selection

Pool rows 248011 by predicate {'open': 248011}; folds (task_id) [2, 3, 8, 12, 17, 24, 25, 40, 41, 43, 45, 46, 47, 48, 49, 50, 51, 62, 64, 67, 70, 72, 91, 95].
Skipped inputs: {}

Selected `C_mlp256_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.881, macro AUROC 0.939. Tied on primary: 3, after AUROC: 3. Exact-AUROC reading -> `A_mlp256_do0.5_wd0.0001_ep20`; single shared threshold -> `C_mlp256_do0.5_wd0.01_ep20`.

## Per predicate (mean LOTO fold balanced accuracy / mean fold AUROC)

| predicate | folds | model | elapsed (norm.) | zero-shot pair | zero-shot sigmoid | phase lookup | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|---|---|---|
| open | 24 | 0.881 / 0.939 | 0.576 / 0.562 | 0.522 / 0.486 | 0.584 / 0.616 | 0.661 / 0.665 | 0.500 | +0.305 | 23/24 (need 20) | YES |

## Per fold (balanced accuracy: model vs elapsed)

- open: task 2: 0.705 vs 0.618, task 3: 0.933 vs 0.623, task 8: 0.503 vs 0.662, task 12: 0.920 vs 0.473, task 17: 0.918 vs 0.605, task 24: 0.923 vs 0.535, task 25: 0.961 vs 0.508, task 40: 0.960 vs 0.472, task 41: 0.966 vs 0.620, task 43: 0.913 vs 0.565, task 45: 0.791 vs 0.593, task 46: 0.951 vs 0.676, task 47: 0.928 vs 0.613, task 48: 0.870 vs 0.548, task 49: 0.933 vs 0.657, task 50: 0.928 vs 0.550, task 51: 0.971 vs 0.567, task 62: 0.949 vs 0.659, task 64: 0.973 vs 0.673, task 67: 0.738 vs 0.648, task 70: 0.948 vs 0.548, task 72: 0.764 vs 0.475, task 91: 0.809 vs 0.447, task 95: 0.887 vs 0.490

## Top 12 configs

| rank | config | macro bacc | macro AUROC | open | macro bacc (shared thr.) |
|---|---|---|---|---|---|
| 1 | C_mlp256_do0.5_wd0.01_ep20 | 0.881 | 0.939 | 0.881 | 0.881 |
| 2 | A_mlp256_do0.5_wd0.0001_ep20 | 0.879 | 0.939 | 0.879 | 0.879 |
| 3 | A_mlp256_do0.5_wd0.01_ep20 | 0.878 | 0.938 | 0.878 | 0.878 |
| 4 | A_mlp64_do0.5_wd0.01_ep20 | 0.871 | 0.934 | 0.871 | 0.871 |
| 5 | A_mlp256_do0.5_wd0.0001_ep5 | 0.860 | 0.929 | 0.860 | 0.860 |
| 6 | C_mlp256_do0.5_wd0.01_ep5 | 0.860 | 0.928 | 0.860 | 0.860 |
| 7 | A_mlp256_do0.5_wd0.01_ep5 | 0.860 | 0.929 | 0.860 | 0.860 |
| 8 | B_mlp256_do0.5_wd0.01_ep20 | 0.853 | 0.926 | 0.853 | 0.853 |
| 9 | A_mlp64_do0.5_wd0.01_ep5 | 0.852 | 0.926 | 0.852 | 0.852 |
| 10 | B_mlp256_do0.5_wd0.01_ep5 | 0.846 | 0.920 | 0.846 | 0.846 |
| 11 | A_linear_wd0.01_ep20 | 0.807 | 0.901 | 0.807 | 0.807 |
| 12 | B_linear_wd0.0001_ep20 | 0.799 | 0.881 | 0.799 | 0.799 |
