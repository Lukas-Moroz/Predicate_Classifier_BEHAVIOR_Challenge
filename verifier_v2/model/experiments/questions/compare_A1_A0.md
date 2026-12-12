# A1 minus A0: headline original-question LOTO balanced accuracy, and inside near-rim false alarms

A0 selected `A_mlp256_do0.5_wd0.01_ep20`, A1 selected `A_mlp256_do0.5_wd0.01_ep20`.

| config | predicate | A0 | A1 | A1-A0 | folds A1 ahead |
|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | inside | 0.708 | 0.735 | +0.027 | 5/6 |
| A_mlp256_do0.5_wd0.01_ep20 | open | 0.875 | 0.877 | +0.002 | 11/24 |
| A_mlp256_do0.5_wd0.01_ep20 | toggled_on | 0.733 | 0.738 | +0.006 | 2/3 |
| A_mlp256_do0.5_wd0.01_ep20 | **macro** | 0.772 | 0.784 | +0.012 | |
| A_mlp256_do0.5_wd0.01_ep5 | inside | 0.688 | 0.705 | +0.016 | 4/6 |
| A_mlp256_do0.5_wd0.01_ep5 | open | 0.864 | 0.868 | +0.004 | 12/24 |
| A_mlp256_do0.5_wd0.01_ep5 | toggled_on | 0.633 | 0.717 | +0.084 | 3/3 |
| A_mlp256_do0.5_wd0.01_ep5 | **macro** | 0.729 | 0.763 | +0.035 | |
| A_mlp64_do0.5_wd0.01_ep20 | inside | 0.645 | 0.714 | +0.069 | 5/6 |
| A_mlp64_do0.5_wd0.01_ep20 | open | 0.868 | 0.874 | +0.005 | 15/24 |
| A_mlp64_do0.5_wd0.01_ep20 | toggled_on | 0.707 | 0.693 | -0.015 | 1/3 |
| A_mlp64_do0.5_wd0.01_ep20 | **macro** | 0.740 | 0.760 | +0.020 | |
| A_mlp64_do0.5_wd0.01_ep5 | inside | 0.643 | 0.684 | +0.041 | 5/6 |
| A_mlp64_do0.5_wd0.01_ep5 | open | 0.857 | 0.859 | +0.002 | 13/24 |
| A_mlp64_do0.5_wd0.01_ep5 | toggled_on | 0.605 | 0.644 | +0.038 | 2/3 |
| A_mlp64_do0.5_wd0.01_ep5 | **macro** | 0.702 | 0.729 | +0.027 | |

Selected vs selected: macro 0.784 - 0.772 = +0.012

## Inside false-alarm rate on the near-rim slice (truth 0, -0.05<=cavity_margin<=0) at each arm's own headline threshold

| config | A0 rim FPR | A1 rim FPR | A0 other-truth0 FPR | A1 other-truth0 FPR | A0 recall | A1 recall | rim folds A1 lower (of scored) |
|---|---|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | 0.551 (n=363) | 0.788 | 0.244 | 0.308 | 0.660 | 0.771 | 1/5 |
| A_mlp256_do0.5_wd0.01_ep5 | 0.573 (n=363) | 0.760 | 0.303 | 0.346 | 0.689 | 0.751 | 0/5 |
| A_mlp64_do0.5_wd0.01_ep20 | 0.488 (n=363) | 0.791 | 0.239 | 0.349 | 0.597 | 0.769 | 0/5 |
| A_mlp64_do0.5_wd0.01_ep5 | 0.565 (n=363) | 0.788 | 0.367 | 0.414 | 0.705 | 0.776 | 1/5 |
