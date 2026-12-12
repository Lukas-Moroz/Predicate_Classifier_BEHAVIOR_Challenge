### oracle crops (A_mlp256_do0.5_wd0.01_ep20)

| predicate | method | mean fold BA (nested thr) | mean fold AUROC | pooled AUROC | per fold BA |
|---|---|---|---|---|---|
| inside | a_global | 0.683 | 0.672 | 0.762 | 50:0.70, 54:0.76, 62:0.49, 67:0.95, 70:0.41, 91:0.78 |
| inside | b_start_K1 | 0.701 | 0.744 | 0.784 | 50:0.69, 54:0.77, 62:0.46, 67:0.93, 70:0.64, 91:0.72 |
| inside | b_start_K3 | 0.708 | 0.740 | 0.777 | 50:0.69, 54:0.77, 62:0.45, 67:0.92, 70:0.70, 91:0.73 |
| inside | b_start_K5 | 0.714 | 0.743 | 0.781 | 50:0.69, 54:0.78, 62:0.44, 67:0.90, 70:0.73, 91:0.75 |
| inside | b_start_K10 | 0.721 | 0.743 | 0.781 | 50:0.70, 54:0.79, 62:0.46, 67:0.94, 70:0.73, 91:0.71 |
| inside | b_start_K20 | 0.727 | 0.740 | 0.785 | 50:0.68, 54:0.80, 62:0.46, 67:0.94, 70:0.71, 91:0.77 |
| inside | c1_zscore | 0.587 | 0.638 | 0.726 | 50:0.67, 54:0.64, 62:0.28, 67:0.73, 70:0.48, 91:0.73 |
| inside | c2_rank | 0.596 | 0.641 | 0.720 | 50:0.68, 54:0.61, 62:0.30, 67:0.77, 70:0.49, 91:0.72 |
| inside | d_runmin | 0.714 | 0.794 | 0.798 | 50:0.69, 54:0.75, 62:0.49, 67:0.92, 70:0.66, 91:0.77 |
| inside | e_mix_K5 | 0.704 | 0.730 | 0.807 | 50:0.75, 54:0.81, 62:0.49, 67:0.95, 70:0.46, 91:0.77 |
| inside | **nested selection** | **0.677** | | | 50:b_start_K20, 54:b_start_K20, 62:b_start_K20, 67:b_start_K20, 70:e_mix_K5, 91:b_start_K10 |
| inside | baseline elapsed_time_norm | 0.724 | 0.745 | | |
| inside | baseline a_global_v3_pooled_thr | 0.687 | nan | | |
| inside | baseline a_global_nested_prior_constraint | 0.683 | 0.672 | | |
| open | a_global | 0.646 | 0.820 | 0.770 | 2:0.52, 8:0.57, 25:0.85, 67:0.54, 70:0.74 |
| open | b_start_K1 | 0.678 | 0.750 | 0.769 | 2:0.67, 8:0.57, 25:0.84, 67:0.58, 70:0.73 |
| open | b_start_K3 | 0.674 | 0.754 | 0.771 | 2:0.67, 8:0.51, 25:0.85, 67:0.61, 70:0.73 |
| open | b_start_K5 | 0.689 | 0.756 | 0.779 | 2:0.73, 8:0.49, 25:0.87, 67:0.63, 70:0.73 |
| open | b_start_K10 | 0.697 | 0.766 | 0.791 | 2:0.75, 8:0.48, 25:0.88, 67:0.64, 70:0.74 |
| open | b_start_K20 | 0.702 | 0.778 | 0.799 | 2:0.76, 8:0.51, 25:0.88, 67:0.64, 70:0.73 |
| open | c1_zscore | 0.629 | 0.673 | 0.671 | 2:0.59, 8:0.45, 25:0.75, 67:0.63, 70:0.72 |
| open | c2_rank | 0.618 | 0.676 | 0.668 | 2:0.60, 8:0.45, 25:0.72, 67:0.64, 70:0.68 |
| open | d_runmin | 0.658 | 0.761 | 0.752 | 2:0.68, 8:0.50, 25:0.79, 67:0.57, 70:0.75 |
| open | e_mix_K5 | 0.699 | 0.799 | 0.798 | 2:0.69, 8:0.53, 25:0.88, 67:0.62, 70:0.76 |
| open | **nested selection** | **0.689** | | | 2:e_mix_K5, 8:b_start_K20, 25:b_start_K20, 67:b_start_K20, 70:b_start_K20 |
| open | baseline elapsed_time_norm | 0.606 | 0.615 | | |
| open | baseline a_global_v3_pooled_thr | 0.713 | nan | | |
| open | baseline a_global_nested_prior_constraint | 0.646 | 0.820 | | |
| toggled_on | a_global | 0.545 | 0.807 | 0.711 | 0:0.50, 70:0.61, 77:0.53 |
| toggled_on | b_start_K1 | 0.688 | 0.744 | 0.720 | 0:0.75, 70:0.63, 77:0.69 |
| toggled_on | b_start_K3 | 0.739 | 0.782 | 0.732 | 0:0.75, 70:0.64, 77:0.82 |
| toggled_on | b_start_K5 | 0.722 | 0.779 | 0.704 | 0:0.74, 70:0.62, 77:0.80 |
| toggled_on | b_start_K10 | 0.670 | 0.797 | 0.639 | 0:0.67, 70:0.61, 77:0.73 |
| toggled_on | b_start_K20 | 0.635 | 0.789 | 0.619 | 0:0.61, 70:0.61, 77:0.69 |
| toggled_on | c1_zscore | 0.617 | 0.730 | 0.747 | 0:0.63, 70:0.55, 77:0.68 |
| toggled_on | c2_rank | 0.630 | 0.728 | 0.744 | 0:0.62, 70:0.56, 77:0.71 |
| toggled_on | d_runmin | 0.654 | 0.817 | 0.645 | 0:0.59, 70:0.67, 77:0.70 |
| toggled_on | e_mix_K5 | 0.653 | 0.801 | 0.742 | 0:0.64, 70:0.61, 77:0.71 |
| toggled_on | **nested selection** | **0.739** | | | 0:b_start_K3, 70:b_start_K3, 77:b_start_K3 |
| toggled_on | baseline elapsed_time_norm | 0.768 | 0.829 | | |
| toggled_on | baseline a_global_v3_pooled_thr | 0.661 | nan | | |
| toggled_on | baseline a_global_nested_prior_constraint | 0.560 | 0.807 | | |

### detector crops (A_mlp256_do0.5_wd0.01_ep20)

| predicate | method | mean fold BA (nested thr) | mean fold AUROC | pooled AUROC | per fold BA |
|---|---|---|---|---|---|
| inside | a_global | 0.675 | 0.732 | 0.752 | 50:0.69, 54:0.78, 62:0.50, 67:0.92, 70:0.41, 91:0.74 |
| inside | b_start_K1 | 0.705 | 0.777 | 0.799 | 50:0.67, 54:0.74, 62:0.53, 67:0.90, 70:0.63, 91:0.77 |
| inside | b_start_K3 | 0.704 | 0.783 | 0.806 | 50:0.67, 54:0.76, 62:0.51, 67:0.90, 70:0.61, 91:0.76 |
| inside | b_start_K5 | 0.713 | 0.783 | 0.807 | 50:0.65, 54:0.77, 62:0.53, 67:0.92, 70:0.64, 91:0.77 |
| inside | b_start_K10 | 0.708 | 0.778 | 0.799 | 50:0.62, 54:0.75, 62:0.55, 67:0.92, 70:0.64, 91:0.76 |
| inside | b_start_K20 | 0.699 | 0.780 | 0.806 | 50:0.62, 54:0.74, 62:0.57, 67:0.91, 70:0.59, 91:0.77 |
| inside | c1_zscore | 0.664 | 0.705 | 0.743 | 50:0.72, 54:0.68, 62:0.54, 67:0.81, 70:0.50, 91:0.73 |
| inside | c2_rank | 0.650 | 0.706 | 0.741 | 50:0.68, 54:0.68, 62:0.51, 67:0.78, 70:0.52, 91:0.72 |
| inside | d_runmin | 0.690 | 0.821 | 0.808 | 50:0.65, 54:0.74, 62:0.52, 67:0.87, 70:0.60, 91:0.75 |
| inside | e_mix_K5 | 0.711 | 0.770 | 0.821 | 50:0.75, 54:0.81, 62:0.52, 67:0.94, 70:0.48, 91:0.77 |
| inside | **nested selection** | **0.685** | | | 50:b_start_K5, 54:b_start_K5, 62:b_start_K5, 67:b_start_K5, 70:e_mix_K5, 91:b_start_K5 |
| inside | baseline elapsed_time_norm | 0.724 | 0.745 | | |
| inside | baseline a_global_v3_pooled_thr | 0.688 | nan | | |
| inside | baseline a_global_nested_prior_constraint | 0.675 | 0.732 | | |
| open | a_global | 0.602 | 0.701 | 0.654 | 2:0.51, 8:0.49, 25:0.66, 67:0.58, 70:0.77 |
| open | b_start_K1 | 0.677 | 0.728 | 0.733 | 2:0.67, 8:0.48, 25:0.93, 67:0.56, 70:0.74 |
| open | b_start_K3 | 0.681 | 0.717 | 0.713 | 2:0.68, 8:0.48, 25:0.93, 67:0.57, 70:0.74 |
| open | b_start_K5 | 0.671 | 0.706 | 0.701 | 2:0.63, 8:0.48, 25:0.93, 67:0.57, 70:0.74 |
| open | b_start_K10 | 0.673 | 0.707 | 0.702 | 2:0.64, 8:0.48, 25:0.94, 67:0.57, 70:0.74 |
| open | b_start_K20 | 0.666 | 0.707 | 0.707 | 2:0.64, 8:0.49, 25:0.93, 67:0.56, 70:0.72 |
| open | c1_zscore | 0.605 | 0.660 | 0.645 | 2:0.54, 8:0.53, 25:0.76, 67:0.52, 70:0.68 |
| open | c2_rank | 0.592 | 0.660 | 0.641 | 2:0.55, 8:0.55, 25:0.68, 67:0.52, 70:0.65 |
| open | d_runmin | 0.659 | 0.754 | 0.737 | 2:0.58, 8:0.49, 25:0.92, 67:0.57, 70:0.72 |
| open | e_mix_K5 | 0.639 | 0.705 | 0.685 | 2:0.55, 8:0.49, 25:0.84, 67:0.54, 70:0.78 |
| open | **nested selection** | **0.673** | | | 2:b_start_K10, 8:b_start_K3, 25:b_start_K3, 67:b_start_K3, 70:b_start_K3 |
| open | baseline elapsed_time_norm | 0.606 | 0.615 | | |
| open | baseline a_global_v3_pooled_thr | 0.591 | nan | | |
| open | baseline a_global_nested_prior_constraint | 0.595 | 0.701 | | |
| toggled_on | a_global | 0.477 | 0.720 | 0.668 | 0:0.50, 70:0.39, 77:0.54 |
| toggled_on | b_start_K1 | 0.595 | 0.691 | 0.587 | 0:0.62, 70:0.51, 77:0.65 |
| toggled_on | b_start_K3 | 0.569 | 0.689 | 0.621 | 0:0.59, 70:0.49, 77:0.62 |
| toggled_on | b_start_K5 | 0.619 | 0.709 | 0.615 | 0:0.63, 70:0.56, 77:0.67 |
| toggled_on | b_start_K10 | 0.571 | 0.718 | 0.599 | 0:0.54, 70:0.57, 77:0.60 |
| toggled_on | b_start_K20 | 0.569 | 0.715 | 0.580 | 0:0.55, 70:0.56, 77:0.59 |
| toggled_on | c1_zscore | 0.571 | 0.735 | 0.741 | 0:0.63, 70:0.41, 77:0.67 |
| toggled_on | c2_rank | 0.581 | 0.739 | 0.744 | 0:0.66, 70:0.40, 77:0.68 |
| toggled_on | d_runmin | 0.682 | 0.793 | 0.651 | 0:0.66, 70:0.64, 77:0.75 |
| toggled_on | e_mix_K5 | 0.548 | 0.719 | 0.651 | 0:0.51, 70:0.50, 77:0.64 |
| toggled_on | **nested selection** | **0.682** | | | 0:d_runmin, 70:d_runmin, 77:d_runmin |
| toggled_on | baseline elapsed_time_norm | 0.768 | 0.829 | | |
| toggled_on | baseline a_global_v3_pooled_thr | 0.544 | nan | | |
| toggled_on | baseline a_global_nested_prior_constraint | 0.518 | 0.720 | | |
