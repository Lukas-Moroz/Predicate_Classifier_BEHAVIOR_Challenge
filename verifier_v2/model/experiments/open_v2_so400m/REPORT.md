# open_v2 encoder-size ablation: base vs so400m (same folds, same configs)

Folds 24; rule: strict gap >= 0.05 and ahead in >= 20. Elapsed (strict) 0.567.
Selected: base `C_mlp256_do0.5_wd0.01_ep20`, so400m `A_mlp256_do0.5_wd0.01_ep20`.

| config | base strict bacc / AUROC | so400m strict bacc / AUROC | delta bacc (folds so400m better) | delta AUROC (folds) | verified base / so400m |
|---|---|---|---|---|---|
| A_linear_wd0.01_ep20 | 0.806 / 0.901 | 0.841 / 0.923 | +0.036 (20/24) | +0.022 (18/24) | True / True |
| A_linear_wd0.01_ep5 | 0.762 / 0.871 | 0.805 / 0.901 | +0.043 (19/24) | +0.030 (20/24) | True / True |
| A_mlp256_do0.5_wd0.0001_ep20 | 0.877 / 0.939 | 0.883 / 0.940 | +0.006 (17/24) | +0.001 (16/24) | True / True |
| A_mlp256_do0.5_wd0.0001_ep5 | 0.858 / 0.929 | 0.870 / 0.941 | +0.012 (15/24) | +0.012 (20/24) | True / True |
| A_mlp256_do0.5_wd0.01_ep20 **(sel so400m)** | 0.876 / 0.938 | 0.883 / 0.944 | +0.007 (18/24) | +0.006 (17/24) | True / True |
| A_mlp256_do0.5_wd0.01_ep5 | 0.859 / 0.929 | 0.868 / 0.941 | +0.009 (16/24) | +0.012 (19/24) | True / True |
| A_mlp64_do0.5_wd0.01_ep20 | 0.871 / 0.934 | 0.878 / 0.938 | +0.008 (17/24) | +0.005 (18/24) | True / True |
| A_mlp64_do0.5_wd0.01_ep5 | 0.851 / 0.926 | 0.869 / 0.943 | +0.018 (19/24) | +0.017 (18/24) | True / True |
| B_linear_wd0.0001_ep20 | 0.797 / 0.881 | 0.832 / 0.900 | +0.035 (21/24) | +0.020 (19/24) | True / True |
| B_linear_wd0.0001_ep5 | 0.770 / 0.857 | 0.816 / 0.887 | +0.045 (22/24) | +0.030 (19/24) | True / True |
| B_mlp256_do0.5_wd0.01_ep20 | 0.851 / 0.926 | 0.853 / 0.932 | +0.003 (14/24) | +0.006 (14/24) | True / True |
| B_mlp256_do0.5_wd0.01_ep5 | 0.844 / 0.920 | 0.850 / 0.927 | +0.006 (15/24) | +0.006 (16/24) | True / True |
| C_mlp256_do0.5_wd0.01_ep20 **(sel base)** | 0.879 / 0.939 | 0.882 / 0.944 | +0.003 (14/24) | +0.005 (15/24) | True / True |
| C_mlp256_do0.5_wd0.01_ep5 | 0.858 / 0.928 | 0.873 / 0.943 | +0.015 (19/24) | +0.015 (19/24) | True / True |
