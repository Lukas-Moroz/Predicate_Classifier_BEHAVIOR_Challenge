# OPEN v2 so400m · verdict

**No evidence that encoder size helps on open_v2.** On `C_mlp256_do0.5_wd0.01_ep20`, the mean paired strict balanced accuracy gain was +0.003069. so400m was strictly ahead in 14/24 folds. The paired AUROC delta was +0.005222.

| Encoder | Strict balanced accuracy | Mean fold AUROC |
|---|---:|---:|
| base | 0.8793 | 0.9389 |
| so400m | 0.8824 | 0.9441 |

The registered rule requires a gain of at least .010 and at least 16 wins in 24 folds, using the fixed base-selected configuration. Each strict threshold is calibrated on the other folds. [Registered design](../model/experiments/open_v2_so400m/DESIGN.md) · [Paired report](../model/experiments/open_v2_so400m/report.json)
