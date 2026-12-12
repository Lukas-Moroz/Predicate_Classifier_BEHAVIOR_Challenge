# spatial LOTO selection siglip-base-p16-384 (SMOKE: plumbing only, NOT a result)

Pool rows 51 by predicate {'inside': 13, 'open': 18, 'toggled_on': 20}; folds [0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91].
Selected `AT_attn_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.799, macro AUROC 0.851; tied primary 2, after AUROC 1; exact-AUROC reading `AT_attn_do0.5_wd0.01_ep20`; shared-threshold reading `AT_attn_do0.5_wd0.01_ep20`.

## Best config per input family

| family | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| G | G_mlp64_do0.5_wd0.0001_ep5 | 0.712 | 0.583 | 0.562 | 0.917 | 0.658 |
| GC | GC_mlp256_do0.2_wd0.0001_ep5 | 0.708 | 0.714 | 0.625 | 0.833 | 0.667 |
| S2 | S2_mlp256_do0.5_wd0.01_ep20 | 0.768 | 0.722 | 0.688 | 0.917 | 0.700 |
| S2C | S2C_linear_wd0.01_ep20 | 0.787 | 0.716 | 0.688 | 0.917 | 0.758 |
| S4 | S4_linear_wd0.01_ep20 | 0.732 | 0.634 | 0.562 | 0.875 | 0.758 |
| S4C | S4C_linear_wd0.01_ep20 | 0.803 | 0.783 | 0.750 | 0.958 | 0.700 |
| AT | AT_attn_do0.5_wd0.01_ep20 | 0.799 | 0.851 | 0.812 | 0.958 | 0.625 |
| ATC | ATC_attn_do0.5_wd0.01_ep20 | 0.764 | 0.799 | 0.875 | 0.917 | 0.500 |

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| 1 | S4C_linear_wd0.01_ep20 | 0.803 | 0.783 | 0.750 | 0.958 | 0.700 |
| 2 | AT_attn_do0.5_wd0.01_ep20 | 0.799 | 0.851 | 0.812 | 0.958 | 0.625 |
| 3 | S2C_linear_wd0.01_ep20 | 0.787 | 0.716 | 0.688 | 0.917 | 0.758 |
| 4 | S4C_mlp256_do0.5_wd0.01_ep20 | 0.782 | 0.735 | 0.688 | 0.958 | 0.700 |
| 5 | S2C_mlp256_do0.5_wd0.01_ep20 | 0.778 | 0.800 | 0.750 | 0.917 | 0.667 |
| 6 | S2_mlp256_do0.5_wd0.01_ep20 | 0.768 | 0.722 | 0.688 | 0.917 | 0.700 |
| 7 | ATC_attn_do0.5_wd0.01_ep20 | 0.764 | 0.799 | 0.875 | 0.917 | 0.500 |
| 8 | S4_linear_wd0.01_ep20 | 0.732 | 0.634 | 0.562 | 0.875 | 0.758 |
| 9 | S2_linear_wd0.01_ep20 | 0.725 | 0.593 | 0.562 | 0.875 | 0.736 |
| 10 | G_mlp64_do0.5_wd0.0001_ep5 | 0.712 | 0.583 | 0.562 | 0.917 | 0.658 |
| 11 | G_mlp64_do0.5_wd0.01_ep5 | 0.712 | 0.583 | 0.562 | 0.917 | 0.658 |
| 12 | GC_mlp256_do0.2_wd0.0001_ep5 | 0.708 | 0.714 | 0.625 | 0.833 | 0.667 |
