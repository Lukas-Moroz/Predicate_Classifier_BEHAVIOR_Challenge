# Selection per arm (headline = original question; LOTO; one pooled-OOF threshold per predicate)


## A0: selected `A_mlp256_do0.5_wd0.01_ep20` (macro bacc 0.772, macro AUROC 0.819; 4 configs complete)

| predicate | folds | model bacc / AUROC | elapsed bacc | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|
| inside | 6 | 0.708 / 0.740 | 0.717 | 0.500 | -0.008 | 4/6 (need 5) | no |
| open | 24 | 0.875 / 0.939 | 0.572 | 0.500 | +0.303 | 23/24 (need 20) | YES |
| toggled_on | 3 | 0.733 / 0.777 | 0.768 | 0.500 | -0.035 | 2/3 (need 3) | no |

| config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | 0.772 | 0.819 | 0.708 | 0.875 | 0.733 |
| A_mlp64_do0.5_wd0.01_ep20 | 0.740 | 0.790 | 0.645 | 0.868 | 0.707 |
| A_mlp256_do0.5_wd0.01_ep5 | 0.729 | 0.791 | 0.688 | 0.864 | 0.633 |
| A_mlp64_do0.5_wd0.01_ep5 | 0.702 | 0.764 | 0.643 | 0.857 | 0.605 |

Inside at the headline threshold: false-alarm rate near-rim (-0.05<=cavity_margin<=0, truth 0) 0.551 (n=363; held 361, not held 2) vs other truth-0 rows 0.244 (n=21265); recall on truth-1 0.660; per fold rim {50: {'n_rim': 116, 'fpr_rim': 0.4482758620689655}, 62: {'n_rim': 49, 'fpr_rim': 0.0}, 67: {'n_rim': 49, 'fpr_rim': 0.7755102040816326}, 70: {'n_rim': 107, 'fpr_rim': 0.6822429906542056}, 91: {'n_rim': 24, 'fpr_rim': 0.9583333333333334}}

Per question (selected config; mean fold bacc / AUROC over scored folds, base rate):

| question group | rows | pos rate | scored folds | bacc | AUROC | pooled AUROC |
|---|---|---|---|---|---|---|
| Q0|inside | 26461 | 0.183 | 6 | 0.708 | 0.740 | 0.761 |
| Q0|open | 250013 | 0.264 | 24 | 0.875 | 0.939 | 0.922 |
| Q0|toggled_on | 6639 | 0.137 | 3 | 0.733 | 0.777 | 0.684 |

## A1: selected `A_mlp256_do0.5_wd0.01_ep20` (macro bacc 0.784, macro AUROC 0.861; 4 configs complete)

| predicate | folds | model bacc / AUROC | elapsed bacc | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|
| inside | 6 | 0.735 / 0.833 | 0.717 | 0.500 | +0.019 | 3/6 (need 5) | no |
| open | 24 | 0.877 / 0.943 | 0.572 | 0.500 | +0.305 | 23/24 (need 20) | YES |
| toggled_on | 3 | 0.738 / 0.806 | 0.768 | 0.500 | -0.030 | 1/3 (need 3) | no |

| config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | 0.784 | 0.861 | 0.735 | 0.877 | 0.738 |
| A_mlp256_do0.5_wd0.01_ep5 | 0.763 | 0.835 | 0.705 | 0.868 | 0.717 |
| A_mlp64_do0.5_wd0.01_ep20 | 0.760 | 0.810 | 0.714 | 0.874 | 0.693 |
| A_mlp64_do0.5_wd0.01_ep5 | 0.729 | 0.789 | 0.684 | 0.859 | 0.644 |

Inside at the headline threshold: false-alarm rate near-rim (-0.05<=cavity_margin<=0, truth 0) 0.788 (n=363; held 361, not held 2) vs other truth-0 rows 0.308 (n=21265); recall on truth-1 0.771; per fold rim {50: {'n_rim': 116, 'fpr_rim': 0.45689655172413796}, 62: {'n_rim': 49, 'fpr_rim': 0.9795918367346939}, 67: {'n_rim': 49, 'fpr_rim': 0.7551020408163265}, 70: {'n_rim': 107, 'fpr_rim': 1.0}, 91: {'n_rim': 24, 'fpr_rim': 0.9583333333333334}}

Per question (selected config; mean fold bacc / AUROC over scored folds, base rate):

| question group | rows | pos rate | scored folds | bacc | AUROC | pooled AUROC |
|---|---|---|---|---|---|---|
| Q0|inside | 26461 | 0.183 | 6 | 0.735 | 0.833 | 0.768 |
| Q0|open | 250013 | 0.264 | 24 | 0.877 | 0.943 | 0.929 |
| Q0|toggled_on | 6639 | 0.137 | 3 | 0.738 | 0.806 | 0.611 |
| Q1|inside | 45752 | 0.578 | 6 | 0.542 | 0.593 | 0.590 |
| Q1|open | 280377 | 0.892 | 23 | 0.828 | 0.919 | 0.945 |

## A3: selected `A_mlp256_do0.5_wd0.01_ep20` (macro bacc 0.758, macro AUROC 0.819; 4 configs complete)

| predicate | folds | model bacc / AUROC | elapsed bacc | majority | gap vs elapsed | folds ahead | visually verified |
|---|---|---|---|---|---|---|---|
| inside | 6 | 0.700 / 0.760 | 0.717 | 0.500 | -0.017 | 4/6 (need 5) | no |
| open | 24 | 0.876 / 0.934 | 0.572 | 0.500 | +0.304 | 23/24 (need 20) | YES |
| toggled_on | 3 | 0.698 / 0.762 | 0.768 | 0.500 | -0.070 | 1/3 (need 3) | no |

| config | macro bacc | macro AUROC | inside | open | toggled_on |
|---|---|---|---|---|---|
| A_mlp256_do0.5_wd0.01_ep20 | 0.758 | 0.819 | 0.700 | 0.876 | 0.698 |
| A_mlp64_do0.5_wd0.01_ep20 | 0.736 | 0.801 | 0.688 | 0.866 | 0.655 |
| A_mlp256_do0.5_wd0.01_ep5 | 0.719 | 0.779 | 0.689 | 0.854 | 0.614 |
| A_mlp64_do0.5_wd0.01_ep5 | 0.692 | 0.734 | 0.685 | 0.842 | 0.549 |

Inside at the headline threshold: false-alarm rate near-rim (-0.05<=cavity_margin<=0, truth 0) 0.587 (n=363; held 361, not held 2) vs other truth-0 rows 0.271 (n=21265); recall on truth-1 0.698; per fold rim {50: {'n_rim': 116, 'fpr_rim': 0.46551724137931033}, 62: {'n_rim': 49, 'fpr_rim': 0.22448979591836735}, 67: {'n_rim': 49, 'fpr_rim': 0.6326530612244898}, 70: {'n_rim': 107, 'fpr_rim': 0.719626168224299}, 91: {'n_rim': 24, 'fpr_rim': 0.9166666666666666}}

Per question (selected config; mean fold bacc / AUROC over scored folds, base rate):

| question group | rows | pos rate | scored folds | bacc | AUROC | pooled AUROC |
|---|---|---|---|---|---|---|
| Q0|inside | 26461 | 0.183 | 6 | 0.700 | 0.760 | 0.773 |
| Q0|open | 250013 | 0.264 | 24 | 0.876 | 0.934 | 0.918 |
| Q0|toggled_on | 6639 | 0.137 | 3 | 0.698 | 0.762 | 0.651 |
| Q6|inside | 26461 | 0.014 | 5 | 0.720 | 0.859 | 0.781 |
