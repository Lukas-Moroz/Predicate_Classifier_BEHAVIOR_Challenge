# open_v2 encoder-size ablation: base vs so400m (same folds, same configs)

Folds 24; rule: strict gap >= 0.05 and ahead in >= 20. Elapsed (strict) 0.567.
Selected: base `C_mlp256_do0.5_wd0.01_ep20`, so400m `C_mlp256_do0.5_wd0.01_ep20`.

| config | base strict bacc / AUROC | so400m strict bacc / AUROC | delta bacc (folds so400m better) | delta AUROC (folds) | verified base / so400m |
|---|---|---|---|---|---|
| A_linear_wd0.01_ep20 | 0.806 / 0.901 | 0.806 / 0.901 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_linear_wd0.01_ep5 | 0.762 / 0.871 | 0.762 / 0.871 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_mlp256_do0.5_wd0.0001_ep20 | 0.877 / 0.939 | 0.877 / 0.939 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_mlp256_do0.5_wd0.0001_ep5 | 0.858 / 0.929 | 0.858 / 0.929 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_mlp256_do0.5_wd0.01_ep20 | 0.876 / 0.938 | 0.876 / 0.938 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_mlp256_do0.5_wd0.01_ep5 | 0.859 / 0.929 | 0.859 / 0.929 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_mlp64_do0.5_wd0.01_ep20 | 0.871 / 0.934 | 0.871 / 0.934 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| A_mlp64_do0.5_wd0.01_ep5 | 0.851 / 0.926 | 0.851 / 0.926 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| B_linear_wd0.0001_ep20 | 0.797 / 0.881 | 0.797 / 0.881 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| B_linear_wd0.0001_ep5 | 0.770 / 0.857 | 0.770 / 0.857 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| B_mlp256_do0.5_wd0.01_ep20 | 0.851 / 0.926 | 0.851 / 0.926 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| B_mlp256_do0.5_wd0.01_ep5 | 0.844 / 0.920 | 0.844 / 0.920 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| C_mlp256_do0.5_wd0.01_ep20 **(sel base)** **(sel so400m)** | 0.879 / 0.939 | 0.879 / 0.939 | +0.000 (0/24) | +0.000 (0/24) | True / True |
| C_mlp256_do0.5_wd0.01_ep5 | 0.858 / 0.928 | 0.858 / 0.928 | +0.000 (0/24) | +0.000 (0/24) | True / True |
