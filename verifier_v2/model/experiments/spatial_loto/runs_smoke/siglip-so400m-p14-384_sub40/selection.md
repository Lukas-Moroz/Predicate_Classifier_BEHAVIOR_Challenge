# spatial LOTO selection siglip-so400m-p14-384 (SMOKE: plumbing only, NOT a result)

Pool rows 51 by predicate {'inside': 13, 'open': 18, 'toggled_on': 20}; folds [0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91].
Selected `ATC_attn_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.868, macro AUROC 0.956; tied primary 2, after AUROC 1; exact-AUROC reading `ATC_attn_do0.5_wd0.01_ep20`; shared-threshold reading `ATC_attn_do0.5_wd0.01_ep20`.

## Best config per input family

| family | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| G | G_mlp64_do0.2_wd0.0001_ep5 | 0.778 | 0.697 | 0.625 | 0.917 | 0.792 |
| GC | GC_mlp256_do0.2_wd0.0001_ep20 | 0.813 | 0.930 | 0.750 | 1.000 | 0.689 |
| S2 | S2_mlp256_do0.5_wd0.01_ep20 | 0.773 | 0.800 | 0.625 | 0.917 | 0.778 |
| S2C | S2C_mlp256_do0.5_wd0.01_ep20 | 0.814 | 0.917 | 0.750 | 1.000 | 0.692 |
| S4 | S4_mlp256_do0.5_wd0.01_ep20 | 0.774 | 0.780 | 0.562 | 0.958 | 0.800 |
| S4C | S4C_linear_wd0.01_ep20 | 0.808 | 0.806 | 0.625 | 1.000 | 0.800 |
| AT | AT_attn_do0.5_wd0.01_ep20 | 0.867 | 0.943 | 0.875 | 0.958 | 0.767 |
| ATC | ATC_attn_do0.5_wd0.01_ep20 | 0.868 | 0.956 | 0.938 | 1.000 | 0.667 |

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| 1 | ATC_attn_do0.5_wd0.01_ep20 | 0.868 | 0.956 | 0.938 | 1.000 | 0.667 |
| 2 | AT_attn_do0.5_wd0.01_ep20 | 0.867 | 0.943 | 0.875 | 0.958 | 0.767 |
| 3 | S2C_mlp256_do0.5_wd0.01_ep20 | 0.814 | 0.917 | 0.750 | 1.000 | 0.692 |
| 4 | GC_mlp256_do0.2_wd0.0001_ep20 | 0.813 | 0.930 | 0.750 | 1.000 | 0.689 |
| 5 | GC_mlp256_do0.2_wd0.01_ep20 | 0.813 | 0.930 | 0.750 | 1.000 | 0.689 |
| 6 | GC_mlp256_do0.5_wd0.0001_ep20 | 0.813 | 0.930 | 0.750 | 1.000 | 0.689 |
| 7 | GC_mlp256_do0.5_wd0.01_ep20 | 0.813 | 0.930 | 0.750 | 1.000 | 0.689 |
| 8 | S4C_linear_wd0.01_ep20 | 0.808 | 0.806 | 0.625 | 1.000 | 0.800 |
| 9 | GC_mlp64_do0.2_wd0.0001_ep5 | 0.806 | 0.909 | 0.750 | 1.000 | 0.667 |
| 10 | GC_mlp64_do0.2_wd0.01_ep5 | 0.806 | 0.909 | 0.750 | 1.000 | 0.667 |
| 11 | GC_mlp64_do0.5_wd0.0001_ep5 | 0.794 | 0.922 | 0.750 | 1.000 | 0.633 |
| 12 | GC_mlp64_do0.5_wd0.01_ep5 | 0.794 | 0.922 | 0.750 | 1.000 | 0.633 |
