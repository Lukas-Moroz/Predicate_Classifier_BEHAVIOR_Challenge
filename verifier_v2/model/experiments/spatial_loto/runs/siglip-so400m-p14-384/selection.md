# spatial LOTO selection siglip-so400m-p14-384

Pool rows 88631 by predicate {'inside': 26237, 'open': 55755, 'toggled_on': 6639}; folds [0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91].
Selected `GC_mlp64_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.727, macro AUROC 0.839; tied primary 7, after AUROC 2; exact-AUROC reading `GC_mlp64_do0.5_wd0.01_ep20`; shared-threshold reading `GC_mlp64_do0.5_wd0.01_ep20`.

## Best config per input family

| family | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| G | G_mlp64_do0.5_wd0.0001_ep20 | 0.728 | 0.832 | 0.678 | 0.727 | 0.780 |
| GC | GC_mlp64_do0.5_wd0.01_ep20 | 0.727 | 0.839 | 0.700 | 0.745 | 0.736 |
| S2 | S2_mlp256_do0.5_wd0.01_ep20 | 0.701 | 0.815 | 0.708 | 0.711 | 0.683 |
| S2C | S2C_linear_wd0.01_ep20 | 0.709 | 0.799 | 0.678 | 0.719 | 0.729 |
| S4 | S4_linear_wd0.01_ep20 | 0.647 | 0.748 | 0.663 | 0.656 | 0.620 |
| S4C | S4C_linear_wd0.01_ep20 | 0.669 | 0.768 | 0.668 | 0.675 | 0.664 |
| AT | AT_attn_do0.5_wd0.01_ep20 | 0.697 | 0.750 | 0.676 | 0.692 | 0.724 |
| ATC | ATC_attn_do0.5_wd0.01_ep20 | 0.667 | 0.747 | 0.668 | 0.731 | 0.603 |

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| 1 | G_mlp64_do0.5_wd0.0001_ep20 | 0.728 | 0.832 | 0.678 | 0.727 | 0.780 |
| 2 | GC_mlp64_do0.5_wd0.01_ep5 | 0.728 | 0.820 | 0.681 | 0.763 | 0.740 |
| 3 | GC_mlp64_do0.5_wd0.0001_ep5 | 0.728 | 0.820 | 0.680 | 0.765 | 0.738 |
| 4 | GC_mlp256_do0.5_wd0.01_ep5 | 0.727 | 0.822 | 0.678 | 0.766 | 0.737 |
| 5 | GC_mlp64_do0.5_wd0.01_ep20 | 0.727 | 0.839 | 0.700 | 0.745 | 0.736 |
| 6 | GC_mlp256_do0.5_wd0.0001_ep5 | 0.726 | 0.822 | 0.679 | 0.765 | 0.734 |
| 7 | GC_mlp64_do0.5_wd0.0001_ep20 | 0.725 | 0.836 | 0.701 | 0.741 | 0.732 |
| 8 | GC_mlp256_do0.2_wd0.01_ep20 | 0.723 | 0.824 | 0.704 | 0.739 | 0.727 |
| 9 | G_mlp64_do0.5_wd0.01_ep20 | 0.722 | 0.831 | 0.673 | 0.727 | 0.767 |
| 10 | GC_mlp256_do0.5_wd0.0001_ep20 | 0.721 | 0.829 | 0.704 | 0.734 | 0.727 |
| 11 | GC_mlp256_do0.5_wd0.01_ep20 | 0.721 | 0.832 | 0.704 | 0.740 | 0.719 |
| 12 | GC_mlp256_do0.2_wd0.0001_ep20 | 0.721 | 0.823 | 0.700 | 0.734 | 0.729 |
