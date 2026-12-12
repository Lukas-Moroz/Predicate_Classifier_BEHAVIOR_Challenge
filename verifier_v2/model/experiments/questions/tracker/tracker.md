# INSIDE tracker: visibility question (D) vs confidence-threshold tracker (B)

Frames 45752 (19291 not_visible), 239 sequences, folds [50, 54, 62, 67, 70, 91]. Truth = label_geometry on all frames. A0 `A_mlp256_do0.5_wd0.01_ep20`, A1 `A_mlp256_do0.5_wd0.01_ep20`. tau_v logit 2.586.

| method | nested-LOTO mean fold bacc | per fold | global choice (k, delta, shift) | global mean |
|---|---|---|---|---|
| B_A0logits | 0.695 | 50: 0.651, 54: 0.712, 62: 0.492, 67: 0.976, 70: 0.496, 91: 0.844 | 12, 0.0, 0.0 | 0.704 |
| B_A1logits | 0.751 | 50: 0.650, 54: 0.722, 62: 0.757, 67: 0.985, 70: 0.745, 91: 0.645 | 12, 0.5, 0.0 | 0.787 |
| D_visibility_question_A1 | 0.739 | 50: 0.589, 54: 0.686, 62: 0.844, 67: 0.979, 70: 0.733, 91: 0.600 | 12, 0.0, -1.0 | 0.777 |
| B_oracle_visibility_A1logits | 0.742 | 50: 0.651, 54: 0.694, 62: 0.628, 67: 0.980, 70: 0.796, 91: 0.703 | 12, 0.0, 0.0 | 0.783 |
| per_frame_all_frames | 0.679 | 50: 0.607, 54: 0.569, 62: 0.594, 67: 0.863, 70: 0.707, 91: 0.732 | coverage 1.000 | |
| per_frame_abstain_predicted_invisible | 0.621 | 50: 0.512, 54: 0.474, 62: 0.471, 67: 0.880, 70: 0.676, 91: 0.712 | coverage 0.454 | |
| per_frame_abstain_true_not_visible | 0.735 | 50: 0.738, 54: 0.744, 62: 0.514, 67: 0.926, 70: 0.684, 91: 0.804 | coverage 0.578 | |
| elapsed_time_norm | 0.674 | 50: 0.581, 54: 0.579, 62: 0.623, 67: 0.772, 70: 0.785, 91: 0.703 | coverage 1.000 | |

Q1 (is visible) on INSIDE frames, predicted from the crop, per fold: 50: bacc 0.505 / AUROC 0.516, 54: bacc 0.577 / AUROC 0.567, 62: bacc 0.519 / AUROC 0.657, 67: bacc 0.525 / AUROC 0.657, 70: bacc 0.535 / AUROC 0.559, 91: bacc 0.588 / AUROC 0.604

Verdict (pre-registered: D beats B if nested mean fold bacc is higher by >= 0.02 and D wins >= 4 of 6 folds): D - B = -0.012, D ahead in 1/6 folds -> no evidence that the visibility question helps. vs B on A0 logits: +0.043 (3/6).
