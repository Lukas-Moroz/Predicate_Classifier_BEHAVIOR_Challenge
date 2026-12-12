# Tracker (experiment 4) on INSIDE LOTO OOF of `A_linear_wd0.0001_ep20`

Frames 9493 (2854 not_visible), 42 (episode, pair) sequences, folds [67, 70]. Truth = simulator `label_geometry`. Global choice k=8, delta=0.0; nested choices task 67: k=12,d=0.0, task 70: k=8,d=0.0

| method | mean LOTO fold bal. acc (all frames) | per fold | coverage |
|---|---|---|---|
| tracker_nested_loto | 0.572 | 67: 0.755, 70: 0.388 | 1.000 |
| tracker_global | 0.664 | 67: 0.941, 70: 0.388 | 1.000 |
| per_frame_not_visible_wrong | 0.383 | 67: 0.526, 70: 0.240 | 1.000 |
| per_frame_abstain_not_visible | 0.533 | 67: 0.716, 70: 0.349 | 0.699 |
| per_frame_predict_not_visible | 0.473 | 67: 0.602, 70: 0.344 | 1.000 |
| elapsed_time_norm | 0.911 | 67: 0.912, 70: 0.909 | 1.000 |
| elapsed_time_norm_nested_thr | 0.873 | 67: 0.912, 70: 0.835 | 1.000 |

| method | target pairs only | visible frames only | accuracy on not_visible frames |
|---|---|---|---|
| tracker_nested_loto | 0.587 | 0.547 | 0.860 |
| per_frame_not_visible_wrong | 0.350 | 0.533 | 0.000 |
| per_frame_predict_not_visible | 0.501 | 0.533 | 0.594 |
| elapsed_time_norm | 0.938 | 0.922 | 0.837 |
