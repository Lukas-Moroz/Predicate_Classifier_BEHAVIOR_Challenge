# Size ablation: SigLIP base (768-d) vs so400m (1152-d), everything else fixed

Source: existing spatial LOTO OOF logits (model/experiments/spatial_loto/runs/*), 50 identical config ids per encoder, same folds/rows/labels. Pool only (no held-out rows). pooled = one threshold over all pool OOF logits (optimistic); strict = per-fold threshold from the other folds. Mean over LOTO folds. 'ahead' = folds where so400m > base. Post-hoc sensitivity analysis, not a pre-registered test.

## Summary over all 50 configs (median of per-config differences so400m - base)

| predicate | folds | median d strict bacc | configs so400m better (strict) | median d AUROC | configs so400m better (AUROC) |
|---|---|---|---|---|---|
| inside | 6 | -0.001 | 24/50 | +0.044 | 35/50 |
| open | 5 | +0.048 | 41/50 | +0.054 | 48/50 |
| toggled_on | 3 | +0.061 | 43/50 | +0.097 | 43/50 |

## By input family (median over configs in family)

| family | predicate | n cfg | base strict | so400m strict | base AUROC | so400m AUROC |
|---|---|---|---|---|---|---|
| AT | inside | 1 | 0.604 | 0.654 | 0.684 | 0.663 |
| AT | open | 1 | 0.642 | 0.620 | 0.843 | 0.818 |
| AT | toggled_on | 1 | 0.532 | 0.722 | 0.777 | 0.770 |
| ATC | inside | 1 | 0.667 | 0.651 | 0.663 | 0.692 |
| ATC | open | 1 | 0.635 | 0.717 | 0.791 | 0.873 |
| ATC | toggled_on | 1 | 0.573 | 0.496 | 0.676 | 0.674 |
| G | inside | 20 | 0.662 | 0.642 | 0.680 | 0.726 |
| G | open | 20 | 0.638 | 0.703 | 0.826 | 0.871 |
| G | toggled_on | 20 | 0.546 | 0.608 | 0.741 | 0.857 |
| GC | inside | 20 | 0.661 | 0.669 | 0.694 | 0.744 |
| GC | open | 20 | 0.637 | 0.717 | 0.826 | 0.886 |
| GC | toggled_on | 20 | 0.506 | 0.584 | 0.721 | 0.815 |
| S2 | inside | 2 | 0.677 | 0.684 | 0.719 | 0.709 |
| S2 | open | 2 | 0.602 | 0.628 | 0.826 | 0.860 |
| S2 | toggled_on | 2 | 0.563 | 0.577 | 0.758 | 0.816 |
| S2C | inside | 2 | 0.671 | 0.679 | 0.701 | 0.705 |
| S2C | open | 2 | 0.601 | 0.666 | 0.823 | 0.876 |
| S2C | toggled_on | 2 | 0.547 | 0.624 | 0.769 | 0.823 |
| S4 | inside | 2 | 0.664 | 0.671 | 0.704 | 0.681 |
| S4 | open | 2 | 0.608 | 0.582 | 0.831 | 0.837 |
| S4 | toggled_on | 2 | 0.554 | 0.533 | 0.769 | 0.731 |
| S4C | inside | 2 | 0.670 | 0.659 | 0.701 | 0.691 |
| S4C | open | 2 | 0.598 | 0.613 | 0.832 | 0.858 |
| S4C | toggled_on | 2 | 0.574 | 0.567 | 0.779 | 0.757 |

## Reference configs (exact pairs)

| config | predicate | base pooled/strict/AUROC | so400m pooled/strict/AUROC | so400m ahead strict / AUROC (folds) |
|---|---|---|---|---|
| G_mlp256_do0.5_wd0.01_ep20 | inside | 0.689 / 0.685 / 0.675 | 0.693 / 0.684 / 0.758 | 3/6 / 6/6 |
| G_mlp256_do0.5_wd0.01_ep20 | open | 0.710 / 0.634 / 0.820 | 0.729 / 0.655 / 0.872 | 3/5 / 4/5 |
| G_mlp256_do0.5_wd0.01_ep20 | toggled_on | 0.664 / 0.509 / 0.808 | 0.719 / 0.621 / 0.904 | 3/3 / 2/3 |
| GC_mlp64_do0.5_wd0.01_ep20 | inside | 0.691 / 0.681 / 0.686 | 0.700 / 0.698 / 0.774 | 4/6 / 5/6 |
| GC_mlp64_do0.5_wd0.01_ep20 | open | 0.702 / 0.617 / 0.819 | 0.745 / 0.679 / 0.886 | 5/5 / 5/5 |
| GC_mlp64_do0.5_wd0.01_ep20 | toggled_on | 0.614 / 0.490 / 0.764 | 0.736 / 0.552 / 0.856 | 3/3 / 2/3 |
| S4_mlp256_do0.5_wd0.01_ep20 | inside | 0.697 / 0.689 / 0.714 | 0.695 / 0.686 / 0.676 | 3/6 / 4/6 |
| S4_mlp256_do0.5_wd0.01_ep20 | open | 0.711 / 0.638 / 0.855 | 0.686 / 0.588 / 0.851 | 0/5 / 3/5 |
| S4_mlp256_do0.5_wd0.01_ep20 | toggled_on | 0.640 / 0.501 / 0.786 | 0.570 / 0.501 / 0.727 | 1/3 / 0/3 |

G = pooled image x text (v3_joint input; base G_mlp256 reproduces v3_joint). GC = G + 2 zero-shot scalars (M2 winner family). S2/S4 = patch grids; C suffix = + scalars; AT/ATC = attention over cells.

## Answer

- inside: strict bacc median -0.001 (so400m better in 24/50 configs); AUROC median +0.044 (35/50).
- open: strict bacc median +0.048 (so400m better in 41/50 configs); AUROC median +0.054 (48/50).
- toggled_on: strict bacc median +0.061 (so400m better in 43/50 configs); AUROC median +0.097 (43/50).
