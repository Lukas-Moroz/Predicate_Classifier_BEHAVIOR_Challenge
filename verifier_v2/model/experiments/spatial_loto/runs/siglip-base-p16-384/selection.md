# spatial LOTO selection siglip-base-p16-384

Pool rows 88631 by predicate {'inside': 26237, 'open': 55755, 'toggled_on': 6639}; folds [0, 2, 8, 25, 50, 54, 62, 67, 70, 77, 91].
Selected `S4_mlp256_do0.5_wd0.01_ep20`: macro LOTO bal. acc 0.683, macro AUROC 0.785; tied primary 4, after AUROC 2; exact-AUROC reading `S4C_mlp256_do0.5_wd0.01_ep20`; shared-threshold reading `S2_mlp256_do0.5_wd0.01_ep20`.

## Best config per input family

| family | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| G | G_mlp256_do0.5_wd0.01_ep20 | 0.687 | 0.767 | 0.689 | 0.710 | 0.664 |
| GC | GC_mlp64_do0.5_wd0.0001_ep20 | 0.669 | 0.761 | 0.691 | 0.695 | 0.623 |
| S2 | S2_mlp256_do0.5_wd0.01_ep20 | 0.673 | 0.799 | 0.701 | 0.696 | 0.623 |
| S2C | S2C_mlp256_do0.5_wd0.01_ep20 | 0.672 | 0.784 | 0.704 | 0.688 | 0.625 |
| S4 | S4_mlp256_do0.5_wd0.01_ep20 | 0.683 | 0.785 | 0.697 | 0.711 | 0.640 |
| S4C | S4C_mlp256_do0.5_wd0.01_ep20 | 0.683 | 0.789 | 0.700 | 0.698 | 0.650 |
| AT | AT_attn_do0.5_wd0.01_ep20 | 0.665 | 0.768 | 0.661 | 0.717 | 0.617 |
| ATC | ATC_attn_do0.5_wd0.01_ep20 | 0.665 | 0.710 | 0.674 | 0.688 | 0.635 |

## Top 12 configs

| rank | config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|---|
| 1 | G_mlp256_do0.5_wd0.01_ep20 | 0.687 | 0.767 | 0.689 | 0.710 | 0.664 |
| 2 | G_mlp256_do0.5_wd0.0001_ep20 | 0.686 | 0.766 | 0.688 | 0.708 | 0.660 |
| 3 | S4_mlp256_do0.5_wd0.01_ep20 | 0.683 | 0.785 | 0.697 | 0.711 | 0.640 |
| 4 | S4C_mlp256_do0.5_wd0.01_ep20 | 0.683 | 0.789 | 0.700 | 0.698 | 0.650 |
| 5 | G_mlp64_do0.5_wd0.0001_ep20 | 0.681 | 0.766 | 0.688 | 0.700 | 0.654 |
| 6 | G_mlp64_do0.5_wd0.01_ep20 | 0.677 | 0.767 | 0.682 | 0.700 | 0.648 |
| 7 | G_mlp64_do0.2_wd0.01_ep20 | 0.676 | 0.756 | 0.689 | 0.723 | 0.615 |
| 8 | G_mlp256_do0.2_wd0.01_ep20 | 0.675 | 0.750 | 0.688 | 0.697 | 0.641 |
| 9 | S2_mlp256_do0.5_wd0.01_ep20 | 0.673 | 0.799 | 0.701 | 0.696 | 0.623 |
| 10 | G_mlp256_do0.2_wd0.0001_ep20 | 0.672 | 0.748 | 0.686 | 0.694 | 0.637 |
| 11 | S2C_mlp256_do0.5_wd0.01_ep20 | 0.672 | 0.784 | 0.704 | 0.688 | 0.625 |
| 12 | G_mlp64_do0.2_wd0.0001_ep20 | 0.670 | 0.755 | 0.690 | 0.717 | 0.603 |
