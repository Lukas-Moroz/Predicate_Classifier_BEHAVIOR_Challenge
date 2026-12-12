# spatial vs v3_joint: LOTO comparison 

Balanced accuracy = mean over the predicate's LOTO folds at that config's one pooled-OOF threshold. 'elapsed' = normalised elapsed-time baseline (non-visual), NOT wall-clock. Rule: gap >= 0.05 and ahead in >= ceil(0.8 folds).
Only the single model selected by `final_m2.py select` carries a pre-specified verdict; other rows are exploratory.

## Macro summary

| source | config | role | macro bacc | macro AUROC |
|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.687 | 0.766 |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.665 | 0.768 |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.665 | 0.710 |
| siglip-base-p16-384 | G_mlp256_do0.5_wd0.01_ep20 | family G | 0.687 | 0.767 |
| siglip-base-p16-384 | GC_mlp64_do0.5_wd0.0001_ep20 | family GC | 0.669 | 0.761 |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.673 | 0.799 |
| siglip-base-p16-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.672 | 0.784 |
| siglip-base-p16-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 (encoder's selected) | 0.683 | 0.785 |
| siglip-base-p16-384 | S4C_mlp256_do0.5_wd0.01_ep20 | family S4C | 0.683 | 0.789 |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.697 | 0.750 |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.667 | 0.747 |
| siglip-so400m-p14-384 | G_mlp64_do0.5_wd0.0001_ep20 | family G | 0.728 | 0.832 |
| siglip-so400m-p14-384 | GC_mlp64_do0.5_wd0.01_ep20 | family GC (encoder's selected) | 0.727 | 0.839 |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.701 | 0.815 |
| siglip-so400m-p14-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.709 | 0.799 |
| siglip-so400m-p14-384 | S4_linear_wd0.01_ep20 | family S4 | 0.647 | 0.748 |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.669 | 0.768 |

## inside  (elapsed-time baseline 0.724 / 0.745; zero-shot sigmoid 0.686)

| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |
|---|---|---|---|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.687 | 0.672 | 0.724 | -0.038 | 4/6 (need 5) | no |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.661 | 0.684 | 0.724 | -0.063 | 2/6 (need 5) | no |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.674 | 0.663 | 0.724 | -0.051 | 3/6 (need 5) | no |
| siglip-base-p16-384 | G_mlp256_do0.5_wd0.01_ep20 | family G | 0.689 | 0.675 | 0.724 | -0.036 | 4/6 (need 5) | no |
| siglip-base-p16-384 | GC_mlp64_do0.5_wd0.0001_ep20 | family GC | 0.691 | 0.695 | 0.724 | -0.034 | 4/6 (need 5) | no |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.701 | 0.747 | 0.724 | -0.023 | 3/6 (need 5) | no |
| siglip-base-p16-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.704 | 0.701 | 0.724 | -0.020 | 4/6 (need 5) | no |
| siglip-base-p16-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 (encoder's selected) | 0.697 | 0.714 | 0.724 | -0.027 | 4/6 (need 5) | no |
| siglip-base-p16-384 | S4C_mlp256_do0.5_wd0.01_ep20 | family S4C | 0.700 | 0.706 | 0.724 | -0.024 | 4/6 (need 5) | no |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.676 | 0.663 | 0.724 | -0.048 | 3/6 (need 5) | no |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.668 | 0.692 | 0.724 | -0.056 | 2/6 (need 5) | no |
| siglip-so400m-p14-384 | G_mlp64_do0.5_wd0.0001_ep20 | family G | 0.678 | 0.739 | 0.724 | -0.046 | 3/6 (need 5) | no |
| siglip-so400m-p14-384 | GC_mlp64_do0.5_wd0.01_ep20 | family GC (encoder's selected) | 0.700 | 0.774 | 0.724 | -0.024 | 4/6 (need 5) | no |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.708 | 0.714 | 0.724 | -0.016 | 4/6 (need 5) | no |
| siglip-so400m-p14-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.678 | 0.712 | 0.724 | -0.046 | 3/6 (need 5) | no |
| siglip-so400m-p14-384 | S4_linear_wd0.01_ep20 | family S4 | 0.663 | 0.686 | 0.724 | -0.061 | 2/6 (need 5) | no |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.668 | 0.690 | 0.724 | -0.056 | 2/6 (need 5) | no |

## open  (elapsed-time baseline 0.606 / 0.615; zero-shot sigmoid 0.556)

| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |
|---|---|---|---|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.713 | 0.820 | 0.606 | +0.108 | 3/5 (need 4) | no |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.717 | 0.843 | 0.606 | +0.112 | 4/5 (need 4) | **YES** |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.688 | 0.791 | 0.606 | +0.082 | 4/5 (need 4) | **YES** |
| siglip-base-p16-384 | G_mlp256_do0.5_wd0.01_ep20 | family G | 0.710 | 0.820 | 0.606 | +0.104 | 3/5 (need 4) | no |
| siglip-base-p16-384 | GC_mlp64_do0.5_wd0.0001_ep20 | family GC | 0.695 | 0.818 | 0.606 | +0.089 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.696 | 0.841 | 0.606 | +0.091 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.688 | 0.830 | 0.606 | +0.082 | 3/5 (need 4) | no |
| siglip-base-p16-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 (encoder's selected) | 0.711 | 0.855 | 0.606 | +0.105 | 4/5 (need 4) | **YES** |
| siglip-base-p16-384 | S4C_mlp256_do0.5_wd0.01_ep20 | family S4C | 0.698 | 0.852 | 0.606 | +0.092 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.692 | 0.818 | 0.606 | +0.086 | 3/5 (need 4) | no |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.731 | 0.873 | 0.606 | +0.125 | 4/5 (need 4) | **YES** |
| siglip-so400m-p14-384 | G_mlp64_do0.5_wd0.0001_ep20 | family G | 0.727 | 0.871 | 0.606 | +0.121 | 4/5 (need 4) | **YES** |
| siglip-so400m-p14-384 | GC_mlp64_do0.5_wd0.01_ep20 | family GC (encoder's selected) | 0.745 | 0.886 | 0.606 | +0.139 | 4/5 (need 4) | **YES** |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.711 | 0.872 | 0.606 | +0.105 | 4/5 (need 4) | **YES** |
| siglip-so400m-p14-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.719 | 0.873 | 0.606 | +0.114 | 4/5 (need 4) | **YES** |
| siglip-so400m-p14-384 | S4_linear_wd0.01_ep20 | family S4 | 0.656 | 0.824 | 0.606 | +0.051 | 4/5 (need 4) | **YES** |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.675 | 0.845 | 0.606 | +0.070 | 4/5 (need 4) | **YES** |

## toggled_on  (elapsed-time baseline 0.768 / 0.829; zero-shot sigmoid 0.530)

| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |
|---|---|---|---|---|---|---|---|---|
| v3_joint | A_mlp256_do0.5_wd0.01_ep20 | v3_joint winner | 0.661 | 0.807 | 0.768 | -0.107 | 1/3 (need 3) | no |
| siglip-base-p16-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.617 | 0.777 | 0.768 | -0.151 | 1/3 (need 3) | no |
| siglip-base-p16-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.635 | 0.676 | 0.768 | -0.133 | 0/3 (need 3) | no |
| siglip-base-p16-384 | G_mlp256_do0.5_wd0.01_ep20 | family G | 0.664 | 0.808 | 0.768 | -0.104 | 1/3 (need 3) | no |
| siglip-base-p16-384 | GC_mlp64_do0.5_wd0.0001_ep20 | family GC | 0.623 | 0.771 | 0.768 | -0.145 | 0/3 (need 3) | no |
| siglip-base-p16-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.623 | 0.807 | 0.768 | -0.145 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S2C_mlp256_do0.5_wd0.01_ep20 | family S2C | 0.625 | 0.820 | 0.768 | -0.143 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S4_mlp256_do0.5_wd0.01_ep20 | family S4 (encoder's selected) | 0.640 | 0.786 | 0.768 | -0.128 | 1/3 (need 3) | no |
| siglip-base-p16-384 | S4C_mlp256_do0.5_wd0.01_ep20 | family S4C | 0.650 | 0.807 | 0.768 | -0.118 | 0/3 (need 3) | no |
| siglip-so400m-p14-384 | AT_attn_do0.5_wd0.01_ep20 | family AT | 0.724 | 0.770 | 0.768 | -0.044 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | ATC_attn_do0.5_wd0.01_ep20 | family ATC | 0.603 | 0.674 | 0.768 | -0.165 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | G_mlp64_do0.5_wd0.0001_ep20 | family G | 0.780 | 0.886 | 0.768 | +0.012 | 2/3 (need 3) | no |
| siglip-so400m-p14-384 | GC_mlp64_do0.5_wd0.01_ep20 | family GC (encoder's selected) | 0.736 | 0.856 | 0.768 | -0.032 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | S2_mlp256_do0.5_wd0.01_ep20 | family S2 | 0.683 | 0.859 | 0.768 | -0.085 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | S2C_linear_wd0.01_ep20 | family S2C | 0.729 | 0.811 | 0.768 | -0.039 | 1/3 (need 3) | no |
| siglip-so400m-p14-384 | S4_linear_wd0.01_ep20 | family S4 | 0.620 | 0.734 | 0.768 | -0.147 | 0/3 (need 3) | no |
| siglip-so400m-p14-384 | S4C_linear_wd0.01_ep20 | family S4C | 0.664 | 0.771 | 0.768 | -0.104 | 0/3 (need 3) | no |

## Sanity: spatial-base `G_*` vs v3_joint `A_*` (same config, same pooled definition; GPU features re-extracted)

| config | v3_joint macro | G macro | diff | inside diff | open diff | toggled_on diff |
|---|---|---|---|---|---|---|
| G_mlp256_do0.5_wd0.01_ep20 | 0.687 | 0.687 | +0.0005 | +0.0019 | -0.0033 | +0.0029 |
| G_mlp256_do0.5_wd0.0001_ep20 | 0.687 | 0.686 | -0.0012 | -0.0002 | +0.0014 | -0.0048 |
| G_mlp64_do0.5_wd0.0001_ep20 | 0.681 | 0.681 | -0.0004 | -0.0001 | +0.0016 | -0.0027 |
| G_mlp64_do0.5_wd0.01_ep20 | 0.678 | 0.677 | -0.0010 | -0.0033 | -0.0012 | +0.0016 |
| G_mlp64_do0.2_wd0.01_ep20 | 0.674 | 0.676 | +0.0018 | +0.0017 | +0.0023 | +0.0013 |
| G_mlp256_do0.2_wd0.01_ep20 | 0.674 | 0.675 | +0.0010 | +0.0000 | -0.0008 | +0.0038 |
| G_mlp256_do0.2_wd0.0001_ep20 | 0.674 | 0.672 | -0.0018 | -0.0009 | -0.0021 | -0.0024 |
| G_mlp64_do0.2_wd0.0001_ep20 | 0.671 | 0.670 | -0.0009 | +0.0003 | -0.0034 | +0.0003 |
| G_mlp256_do0.5_wd0.0001_ep5 | 0.665 | 0.666 | +0.0016 | +0.0036 | +0.0019 | -0.0006 |
| G_mlp256_do0.5_wd0.01_ep5 | 0.665 | 0.666 | +0.0008 | +0.0010 | +0.0008 | +0.0006 |
| G_mlp256_do0.2_wd0.0001_ep5 | 0.664 | 0.665 | +0.0004 | -0.0002 | +0.0005 | +0.0008 |
| G_mlp256_do0.2_wd0.01_ep5 | 0.664 | 0.665 | +0.0010 | +0.0005 | +0.0010 | +0.0017 |
| G_mlp64_do0.5_wd0.01_ep5 | 0.661 | 0.661 | +0.0000 | +0.0000 | +0.0001 | +0.0000 |
| G_mlp64_do0.5_wd0.0001_ep5 | 0.660 | 0.660 | +0.0007 | +0.0000 | -0.0001 | +0.0020 |
| G_linear_wd0.01_ep5 | 0.658 | 0.658 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| G_linear_wd0.0001_ep5 | 0.657 | 0.657 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| G_mlp64_do0.2_wd0.01_ep5 | 0.646 | 0.645 | -0.0002 | -0.0011 | +0.0001 | +0.0003 |
| G_mlp64_do0.2_wd0.0001_ep5 | 0.645 | 0.645 | -0.0001 | +0.0002 | -0.0001 | -0.0004 |
| G_linear_wd0.01_ep20 | 0.636 | 0.636 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| G_linear_wd0.0001_ep20 | 0.636 | 0.636 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |

max |macro diff| over 20 configs: 0.0018
