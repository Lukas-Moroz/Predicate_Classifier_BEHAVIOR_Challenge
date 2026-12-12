| predicate (folds) | oracle bacc / AUROC | detector bacc / AUROC | Δ bacc | Δ AUROC | detector at oracle thr. | folds worse | elapsed | gap vs elapsed (oracle → detector) | verified oracle → detector |
|---|---|---|---|---|---|---|---|---|---|
| inside (6) | 0.687 / 0.672 | 0.688 / 0.732 | +0.002 | +0.061 | 0.688 | 2/6 | 0.724 | -0.038 → -0.036 | no → no |
| open (5) | 0.713 / 0.820 | 0.658 / 0.701 | -0.055 | -0.120 | 0.591 | 2/5 | 0.606 | +0.108 → +0.052 | no → no |
| toggled_on (3) | 0.661 / 0.807 | 0.591 / 0.720 | -0.070 | -0.087 | 0.544 | 2/3 | 0.768 | -0.107 → -0.177 | no → no |

Per fold (bacc oracle → detector):
- inside: 50: 0.729→0.733, 54: 0.764→0.814, 62: 0.488→0.501, 67: 0.953→0.927, 70: 0.413→0.413, 91: 0.774→0.743
- open: 2: 0.816→0.512, 8: 0.604→0.492, 25: 0.852→0.924, 67: 0.541→0.586, 70: 0.754→0.774
- toggled_on: 0: 0.763→0.719, 70: 0.692→0.489, 77: 0.528→0.564

Slices (usable rows; accuracy oracle → detector; each at its own pooled threshold):

| predicate | slice | n (pos) | acc oracle → detector | bacc oracle → detector | AUROC oracle → detector | predictions changed |
|---|---|---|---|---|---|---|
| inside | all_usable | 26237 (4714) | 0.765 → 0.748 | 0.725 → 0.724 | 0.762 → 0.752 | 8.2% |
| inside | no_detection | 141 (11) | 0.809 → 0.504 | 0.730 → 0.564 | 0.607 → 0.617 | 30.5% |
| inside | detected | 26096 (4703) | 0.764 → 0.749 | 0.725 → 0.725 | 0.762 → 0.753 | 8.1% |
| inside | confused_centre | 2325 (388) | 0.757 → 0.770 | 0.605 → 0.593 | 0.580 → 0.566 | 16.0% |
| inside | not_confused | 23771 (4315) | 0.765 → 0.747 | 0.735 → 0.736 | 0.775 → 0.769 | 7.3% |
| inside | confused_iou_lt_0.3 | 2153 (172) | 0.869 → 0.863 | 0.509 → 0.504 | 0.402 → 0.495 | 10.4% |
| inside | role_distractor__confused_centre | 127 (0) | 0.984 → 0.984 | - | - | 3.1% |
| inside | role_distractor__all | 4479 (0) | 0.825 → 0.819 | - | - | 3.4% |
| inside | role_target__confused_centre | 2198 (388) | 0.743 → 0.758 | 0.599 → 0.589 | 0.570 → 0.550 | 16.8% |
| inside | role_target__all | 21758 (4714) | 0.752 → 0.733 | 0.720 → 0.716 | 0.765 → 0.748 | 9.2% |
| open | all_usable | 55755 (19329) | 0.682 → 0.739 | 0.696 → 0.637 | 0.770 → 0.654 | 36.9% |
| open | detected | 55755 (19329) | 0.682 → 0.739 | 0.696 → 0.637 | 0.770 → 0.654 | 36.9% |
| open | confused_centre | 10993 (3556) | 0.676 → 0.649 | 0.621 → 0.480 | 0.719 → 0.297 | 30.2% |
| open | not_confused | 44762 (15773) | 0.684 → 0.762 | 0.711 → 0.673 | 0.791 → 0.723 | 38.6% |
| open | confused_iou_lt_0.3 | 22606 (6919) | 0.600 → 0.678 | 0.611 → 0.490 | 0.651 → 0.349 | 48.3% |
| open | role_distractor__confused_centre | 5931 (0) | 0.784 → 0.949 | - | - | 21.9% |
| open | role_distractor__all | 19867 (0) | 0.743 → 0.964 | - | - | 24.1% |
| open | role_target__confused_centre | 5062 (3556) | 0.550 → 0.297 | 0.609 → 0.499 | 0.659 → 0.596 | 39.9% |
| open | role_target__all | 35888 (19329) | 0.648 → 0.615 | 0.641 → 0.641 | 0.717 → 0.706 | 44.0% |
| toggled_on | all_usable | 6639 (911) | 0.479 → 0.517 | 0.653 → 0.627 | 0.711 → 0.668 | 24.0% |
| toggled_on | no_detection | 1 (0) | 1.000 → 1.000 | - | - | 0.0% |
| toggled_on | detected | 6638 (911) | 0.479 → 0.517 | 0.653 → 0.627 | 0.711 → 0.668 | 24.0% |
| toggled_on | confused_centre | 714 (12) | 0.256 → 0.189 | 0.581 → 0.547 | 0.515 → 0.492 | 27.7% |
| toggled_on | not_confused | 5924 (899) | 0.506 → 0.557 | 0.665 → 0.647 | 0.726 → 0.698 | 23.5% |
| toggled_on | confused_iou_lt_0.3 | 1782 (92) | 0.250 → 0.272 | 0.594 → 0.601 | 0.806 → 0.691 | 26.8% |
| toggled_on | role_target__confused_centre | 714 (12) | 0.256 → 0.189 | 0.581 → 0.547 | 0.515 → 0.492 | 27.7% |
| toggled_on | role_target__all | 6639 (911) | 0.479 → 0.517 | 0.653 → 0.627 | 0.711 → 0.668 | 24.0% |
