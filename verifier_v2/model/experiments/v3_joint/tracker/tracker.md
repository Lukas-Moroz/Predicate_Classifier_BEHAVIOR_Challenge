# Tracker (experiment 4) on INSIDE LOTO OOF of `A_mlp256_do0.5_wd0.01_ep20`

Frames 45752 (19291 not_visible), 239 (episode, pair) sequences, folds [50, 54, 62, 67, 70, 91]. Truth = simulator `label_geometry`. Global choice k=3, delta=0.5; nested choices task 50: k=3,d=0.5, task 54: k=8,d=0.0, task 62: k=3,d=0.5, task 67: k=3,d=0.5, task 70: k=3,d=0.5, task 91: k=3,d=0.0

| method | mean LOTO fold bal. acc (all frames) | per fold | coverage |
|---|---|---|---|
| tracker_nested_loto | 0.673 | 50: 0.638, 54: 0.692, 62: 0.500, 67: 0.971, 70: 0.437, 91: 0.803 | 1.000 |
| tracker_global | 0.680 | 50: 0.638, 54: 0.726, 62: 0.500, 67: 0.971, 70: 0.437, 91: 0.807 | 1.000 |
| per_frame_not_visible_wrong | 0.423 | 50: 0.557, 54: 0.282, 62: 0.296, 67: 0.691, 70: 0.282, 91: 0.429 | 1.000 |
| per_frame_abstain_not_visible | 0.686 | 50: 0.728, 54: 0.763, 62: 0.488, 67: 0.950, 70: 0.411, 91: 0.774 | 0.578 |
| per_frame_predict_not_visible | 0.630 | 50: 0.603, 54: 0.657, 62: 0.488, 67: 0.855, 70: 0.436, 91: 0.738 | 1.000 |
| elapsed_time_norm | 0.674 | 50: 0.581, 54: 0.579, 62: 0.623, 67: 0.772, 70: 0.785, 91: 0.703 | 1.000 |
| elapsed_time_norm_nested_thr | 0.653 | 50: 0.568, 54: 0.553, 62: 0.623, 67: 0.686, 70: 0.785, 91: 0.703 | 1.000 |

| method | target pairs only | visible frames only | accuracy on not_visible frames |
|---|---|---|---|
| tracker_nested_loto | 0.674 | 0.698 | 0.692 |
| per_frame_not_visible_wrong | 0.403 | 0.686 | 0.000 |
| per_frame_predict_not_visible | 0.628 | 0.686 | 0.638 |
| elapsed_time_norm | 0.687 | 0.652 | 0.690 |
