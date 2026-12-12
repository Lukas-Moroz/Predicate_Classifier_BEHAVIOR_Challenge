# spatial vs v3_joint: LOTO comparison SMOKE (plumbing only, not a result)

Balanced accuracy = mean over the predicate's LOTO folds at that config's one pooled-OOF threshold. 'elapsed' = normalised elapsed-time baseline (non-visual), NOT wall-clock. Rule: gap >= 0.05 and ahead in >= ceil(0.8 folds).
Only the single model selected by `final_m2.py select` carries a pre-specified verdict; other rows are exploratory.

**Flags:** siglip-base-p16-384: SMOKE; siglip-so400m-p14-384: SMOKE

## Macro summary

| source | config | role | macro bacc | macro AUROC |
|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.687 | 0.766 |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT (encoder's selected) | 0.799 | 0.851 |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.764 | 0.799 |
| siglip-base-p16-384 | G_mlp64_do0.5_wd0.0001_ep5 | family G | 0.712 | 0.583 |
| siglip-base-p16-384 | GC_mlp256_do0.2_wd0.0001_ep5 | family GC | 0.708 | 0.714 |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.768 | 0.722 |
| siglip-base-p16-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.787 | 0.716 |
| siglip-base-p16-384 | S4_linear_wd0.01_ep20 | family S4 | 0.732 | 0.634 |
| siglip-base-p16-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.803 | 0.783 |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.867 | 0.943 |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC (encoder's selected) | 0.868 | 0.956 |
| siglip-so400m-p14-384 | G_mlp64_do0.2_wd0.0001_ep5 | family G | 0.778 | 0.697 |
| siglip-so400m-p14-384 | GC_mlp256_do0.2_wd0.0001_ep20 | family GC | 0.813 | 0.930 |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.773 | 0.800 |
| siglip-so400m-p14-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.814 | 0.917 |
| siglip-so400m-p14-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 | 0.774 | 0.780 |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.808 | 0.806 |

## inside  (elapsed-time baseline 0.724 / 0.745; zero-shot sigmoid 0.686)

| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |
|---|---|---|---|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.687 | 0.672 | 0.724 | -0.038 | 4/6 (need 5) | no |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT (encoder's selected) | 0.812 | 1.000 | 0.688 | +0.125 | 1/6 (need 5) | no |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.875 | 1.000 | 0.688 | +0.188 | 2/6 (need 5) | no |
| siglip-base-p16-384 | G_mlp64_do0.5_wd0.0001_ep5 | family G | 0.562 | 0.188 | 0.688 | -0.125 | 1/6 (need 5) | no |
| siglip-base-p16-384 | GC_mlp256_do0.2_wd0.0001_ep5 | family GC | 0.625 | 0.688 | 0.688 | -0.062 | 1/6 (need 5) | no |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.688 | 0.500 | 0.688 | +0.000 | 2/6 (need 5) | no |
| siglip-base-p16-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.688 | 0.438 | 0.688 | +0.000 | 2/6 (need 5) | no |
| siglip-base-p16-384 | S4_linear_wd0.01_ep20 | family S4 | 0.562 | 0.188 | 0.688 | -0.125 | 1/6 (need 5) | no |
| siglip-base-p16-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.750 | 0.562 | 0.688 | +0.062 | 2/6 (need 5) | no |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.875 | 1.000 | 0.688 | +0.188 | 2/6 (need 5) | no |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC (encoder's selected) | 0.938 | 1.000 | 0.688 | +0.250 | 3/6 (need 5) | no |
| siglip-so400m-p14-384 | G_mlp64_do0.2_wd0.0001_ep5 | family G | 0.625 | 0.438 | 0.688 | -0.062 | 1/6 (need 5) | no |
| siglip-so400m-p14-384 | GC_mlp256_do0.2_wd0.0001_ep20 | family GC | 0.750 | 0.938 | 0.688 | +0.062 | 2/6 (need 5) | no |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.625 | 0.688 | 0.688 | -0.062 | 1/6 (need 5) | no |
| siglip-so400m-p14-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.750 | 0.938 | 0.688 | +0.062 | 2/6 (need 5) | no |
| siglip-so400m-p14-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 | 0.562 | 0.625 | 0.688 | -0.125 | 1/6 (need 5) | no |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.625 | 0.625 | 0.688 | -0.062 | 1/6 (need 5) | no |

## open  (elapsed-time baseline 0.606 / 0.615; zero-shot sigmoid 0.556)

| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |
|---|---|---|---|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.713 | 0.820 | 0.606 | +0.108 | 3/5 (need 4) | no |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT (encoder's selected) | 0.958 | 1.000 | 0.500 | +0.458 | 3/5 (need 4) | no |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.917 | 0.958 | 0.500 | +0.417 | 3/5 (need 4) | no |
| siglip-base-p16-384 | G_mlp64_do0.5_wd0.0001_ep5 | family G | 0.917 | 0.958 | 0.500 | +0.417 | 3/5 (need 4) | no |
| siglip-base-p16-384 | GC_mlp256_do0.2_wd0.0001_ep5 | family GC | 0.833 | 0.750 | 0.500 | +0.333 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.917 | 0.917 | 0.500 | +0.417 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.917 | 0.917 | 0.500 | +0.417 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S4_linear_wd0.01_ep20 | family S4 | 0.875 | 0.958 | 0.500 | +0.375 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.958 | 0.958 | 0.500 | +0.458 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.958 | 1.000 | 0.500 | +0.458 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC (encoder's selected) | 1.000 | 1.000 | 0.500 | +0.500 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | G_mlp64_do0.2_wd0.0001_ep5 | family G | 0.917 | 0.958 | 0.500 | +0.417 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | GC_mlp256_do0.2_wd0.0001_ep20 | family GC | 1.000 | 1.000 | 0.500 | +0.500 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.917 | 0.958 | 0.500 | +0.417 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 1.000 | 1.000 | 0.500 | +0.500 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 | 0.958 | 0.958 | 0.500 | +0.458 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 1.000 | 1.000 | 0.500 | +0.500 | 3/5 (need 4) | no |

## toggled_on  (elapsed-time baseline 0.768 / 0.829; zero-shot sigmoid 0.530)

| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |
|---|---|---|---|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.661 | 0.807 | 0.768 | -0.107 | 1/3 (need 3) | no |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT (encoder's selected) | 0.625 | 0.554 | 0.764 | -0.139 | 1/3 (need 3) | no |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.500 | 0.438 | 0.764 | -0.264 | 0/3 (need 3) | no |
| siglip-base-p16-384 | G_mlp64_do0.5_wd0.0001_ep5 | family G | 0.658 | 0.603 | 0.764 | -0.106 | 1/3 (need 3) | no |
| siglip-base-p16-384 | GC_mlp256_do0.2_wd0.0001_ep5 | family GC | 0.667 | 0.704 | 0.764 | -0.097 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.700 | 0.748 | 0.764 | -0.064 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.758 | 0.793 | 0.764 | -0.006 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S4_linear_wd0.01_ep20 | family S4 | 0.758 | 0.756 | 0.764 | -0.006 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.700 | 0.830 | 0.764 | -0.064 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.767 | 0.830 | 0.764 | +0.003 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC (encoder's selected) | 0.667 | 0.867 | 0.764 | -0.097 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | G_mlp64_do0.2_wd0.0001_ep5 | family G | 0.792 | 0.694 | 0.764 | +0.028 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | GC_mlp256_do0.2_wd0.0001_ep20 | family GC | 0.689 | 0.852 | 0.764 | -0.075 | 0/3 (need 3) | no |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.778 | 0.756 | 0.764 | +0.014 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.692 | 0.815 | 0.764 | -0.072 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 | 0.800 | 0.756 | 0.764 | +0.036 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.800 | 0.793 | 0.764 | +0.036 | 1/3 (need 3) | no |

## Sanity: spatial-base `G_*` vs v3_joint `A_*` (same config, same pooled definition; GPU features re-extracted)

| config | v3_joint macro | G macro | diff | inside diff | open diff | toggled_on diff |
|---|---|---|---|---|---|---|
| G_mlp64_do0.5_wd0.0001_ep5 | 0.660 | 0.712 | +0.0530 | -0.1031 | +0.2205 | +0.0416 |
| G_mlp64_do0.5_wd0.01_ep5 | 0.661 | 0.712 | +0.0517 | -0.1065 | +0.2210 | +0.0404 |
| G_mlp64_do0.2_wd0.0001_ep5 | 0.645 | 0.692 | +0.0473 | -0.0983 | +0.1434 | +0.0968 |
| G_mlp64_do0.2_wd0.01_ep5 | 0.646 | 0.692 | +0.0465 | -0.1038 | +0.1433 | +0.1001 |
| G_mlp256_do0.2_wd0.0001_ep20 | 0.674 | 0.644 | -0.0306 | -0.0619 | -0.1123 | +0.0825 |
| G_mlp256_do0.2_wd0.01_ep20 | 0.674 | 0.644 | -0.0306 | -0.0625 | -0.1143 | +0.0850 |
| G_mlp256_do0.5_wd0.0001_ep20 | 0.687 | 0.623 | -0.0640 | -0.1260 | -0.1235 | +0.0575 |
| G_mlp256_do0.5_wd0.01_ep20 | 0.687 | 0.623 | -0.0643 | -0.1242 | -0.1300 | +0.0612 |
| G_mlp64_do0.2_wd0.0001_ep20 | 0.671 | 0.623 | -0.0482 | -0.1275 | -0.1368 | +0.1199 |
| G_mlp64_do0.2_wd0.01_ep20 | 0.674 | 0.623 | -0.0511 | -0.1250 | -0.1369 | +0.1086 |
| G_mlp256_do0.2_wd0.0001_ep5 | 0.664 | 0.623 | -0.0417 | -0.1094 | -0.1255 | +0.1098 |
| G_mlp256_do0.2_wd0.01_ep5 | 0.664 | 0.623 | -0.0409 | -0.1081 | -0.1247 | +0.1101 |
| G_mlp64_do0.5_wd0.0001_ep20 | 0.681 | 0.615 | -0.0659 | -0.1252 | -0.1154 | +0.0428 |
| G_mlp64_do0.5_wd0.01_ep20 | 0.678 | 0.615 | -0.0626 | -0.1233 | -0.1179 | +0.0533 |
| G_mlp256_do0.5_wd0.0001_ep5 | 0.665 | 0.613 | -0.0511 | -0.1111 | -0.1120 | +0.0698 |
| G_mlp256_do0.5_wd0.01_ep5 | 0.665 | 0.613 | -0.0513 | -0.1116 | -0.1147 | +0.0725 |
| G_linear_wd0.0001_ep20 | 0.636 | 0.595 | -0.0410 | -0.1111 | -0.1256 | +0.1139 |
| G_linear_wd0.01_ep20 | 0.636 | 0.595 | -0.0410 | -0.1109 | -0.1262 | +0.1142 |
| G_linear_wd0.0001_ep5 | 0.657 | 0.588 | -0.0695 | -0.0484 | -0.1351 | -0.0249 |
| G_linear_wd0.01_ep5 | 0.658 | 0.588 | -0.0696 | -0.0485 | -0.1353 | -0.0249 |

max |macro diff| over 20 configs: 0.0696
