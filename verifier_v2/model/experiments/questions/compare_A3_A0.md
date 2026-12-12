# A3 minus A0: headline original-question LOTO balanced accuracy, and inside near-rim false alarms

A0 selected `A_mlp256_do0.5_wd0.01_ep20`, A3 selected `A_mlp256_do0.5_wd0.01_ep20`.

| config | predicate | A0 | A3 | A3-A0 | folds A3 ahead |
|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | inside | 0.708 | 0.700 | -0.008 | 4/6 |
| A_mlp256_do0.5_wd0.01_ep20 | open | 0.875 | 0.876 | +0.001 | 10/24 |
| A_mlp256_do0.5_wd0.01_ep20 | toggled_on | 0.733 | 0.698 | -0.035 | 1/3 |
| A_mlp256_do0.5_wd0.01_ep20 | **macro** | 0.772 | 0.758 | -0.014 | |
| A_mlp256_do0.5_wd0.01_ep5 | inside | 0.688 | 0.689 | +0.001 | 3/6 |
| A_mlp256_do0.5_wd0.01_ep5 | open | 0.864 | 0.854 | -0.010 | 6/24 |
| A_mlp256_do0.5_wd0.01_ep5 | toggled_on | 0.633 | 0.614 | -0.019 | 0/3 |
| A_mlp256_do0.5_wd0.01_ep5 | **macro** | 0.729 | 0.719 | -0.010 | |
| A_mlp64_do0.5_wd0.01_ep20 | inside | 0.645 | 0.688 | +0.043 | 3/6 |
| A_mlp64_do0.5_wd0.01_ep20 | open | 0.868 | 0.866 | -0.003 | 9/24 |
| A_mlp64_do0.5_wd0.01_ep20 | toggled_on | 0.707 | 0.655 | -0.053 | 0/3 |
| A_mlp64_do0.5_wd0.01_ep20 | **macro** | 0.740 | 0.736 | -0.004 | |
| A_mlp64_do0.5_wd0.01_ep5 | inside | 0.643 | 0.685 | +0.041 | 5/6 |
| A_mlp64_do0.5_wd0.01_ep5 | open | 0.857 | 0.842 | -0.015 | 2/24 |
| A_mlp64_do0.5_wd0.01_ep5 | toggled_on | 0.605 | 0.549 | -0.056 | 1/3 |
| A_mlp64_do0.5_wd0.01_ep5 | **macro** | 0.702 | 0.692 | -0.010 | |

Selected vs selected: macro 0.758 - 0.772 = -0.014

## Inside false-alarm rate on the near-rim slice (truth 0, -0.05<=cavity_margin<=0) at each arm's own headline threshold

| config | A0 rim FPR | A3 rim FPR | A0 other-truth0 FPR | A3 other-truth0 FPR | A0 recall | A3 recall | rim folds A3 lower (of scored) |
|---|---|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | 0.551 (n=363) | 0.587 | 0.244 | 0.271 | 0.660 | 0.698 | 2/5 |
| A_mlp256_do0.5_wd0.01_ep5 | 0.573 (n=363) | 0.658 | 0.303 | 0.337 | 0.689 | 0.717 | 0/5 |
| A_mlp64_do0.5_wd0.01_ep20 | 0.488 (n=363) | 0.603 | 0.239 | 0.323 | 0.597 | 0.694 | 0/5 |
| A_mlp64_do0.5_wd0.01_ep5 | 0.565 (n=363) | 0.623 | 0.367 | 0.346 | 0.705 | 0.730 | 2/5 |
