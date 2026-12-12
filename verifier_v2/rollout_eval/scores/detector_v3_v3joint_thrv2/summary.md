# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt', 'config_id': 'A_mlp256_do0.5_wd0.01_ep20', 'train_rows': 'pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1', 'n_train_rows': 88631, 'threshold_rule_v2': {'inside': {'threshold_logit': -0.06001526117324829, 'old_threshold_logit': -0.4298761487007141, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.17966993177573656, 'n_pool': 26237, 'folds': [50, 54, 62, 67, 70, 91], 'macro_ba_new': 0.6874102254490895, 'macro_ba_at_old': 0.6866681613498947, 'pred_pos_rate_new': 0.27930022487327055, 'pred_pos_rate_old': 0.29382170217631587, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'open': {'threshold_logit': -4.387665271759033, 'old_threshold_logit': -5.616735458374023, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.3466774280333602, 'n_pool': 55755, 'folds': [2, 8, 25, 67, 70], 'macro_ba_new': 0.715377583717311, 'macro_ba_at_old': 0.7132906387829889, 'pred_pos_rate_new': 0.420159626939288, 'pred_pos_rate_old': 0.48469195587839653, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'toggled_on': {'threshold_logit': -6.225625514984131, 'old_threshold_logit': -11.834922790527344, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.137219460762163, 'n_pool': 6639, 'folds': [0, 70, 77], 'macro_ba_new': 0.6019432492335798, 'macro_ba_at_old': 0.6609861948939034, 'pred_pos_rate_new': 0.23331827082391932, 'pred_pos_rate_old': 0.6288597680373551, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}}}`; thresholds (logit): {"inside": -0.06, "open": -4.388, "toggled_on": -6.226}; rows with feature 159640/355678 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 34489 | 15 | 34474 | 0.679 | 0.573 | 0.467 | 0.321 | 0.630 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 124204 | 11313 | 112891 | 0.892 | 0.526 | 0.078 | 0.027 | 0.662 |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 752 | 0 | 752 | 0.997 | n/a | n/a | 0.003 | n/a |
| 25 | open | TRAINED task (OPEN training task 25, demos; new instance) | 195 | 0 | 195 | 0.821 | n/a | n/a | 0.179 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 376 (6536) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 376 (6536) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 195 (6536) | 0 | 0.821 | n/a | 0.179 | 35 | 6 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 415 (2635) | 23 | 0.942 | 0.499 | 0.003 | 1 | 1 | 0.902 | 0.018, 0.056, 0.005, 0.390, 0.018 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 2164 (2635) | 664 | 0.688 | 0.497 | 0.009 | 13 | 2 | 0.381 | 0.146, 0.519, 0.707, 0.471, 0.472 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 288 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 2269 (2635) | 0 | 0.959 | n/a | 0.041 | 92 | 5 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 2079 (2635) | 0 | 0.956 | n/a | 0.044 | 92 | 5 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 1109 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 2286 (2635) | 0 | 0.993 | n/a | 0.007 | 16 | 2 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 2250 (2635) | 286 | 0.868 | 0.500 | 0.007 | 14 | 2 | 0.631 | 0.115, 0.773, 0.480, 0.183, 0.061 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 2181 (2635) | 0 | 0.993 | n/a | 0.007 | 16 | 2 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 2326 (2635) | 0 | 0.981 | n/a | 0.019 | 44 | 3 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 2304 (2635) | 0 | 0.981 | n/a | 0.019 | 44 | 3 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1609 (2635) | 0 | 0.981 | n/a | 0.019 | 31 | 3 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 277 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 175 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 163 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 1719 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 1774 (2635) | 33 | 0.980 | 0.499 | 0.001 | 2 | 1 | 0.735 | 0.082, 0.092, 0.384, 0.570, 0.659 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 1724 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 112 (2635) | 0 | 0.991 | n/a | 0.009 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 338 (2635) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 331 (2635) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 1622 (2635) | 580 | 0.744 | 0.659 | 0.041 | 43 | 5 | 0.794 | 0.093, 0.008, 0.016, 0.015, 0.024 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 1608 (2635) | 958 | 0.536 | 0.606 | 0.029 | 19 | 2 | 0.766 | 0.068, 0.146, 0.089, 0.080, 0.148 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 658 (2635) | 0 | 0.968 | n/a | 0.032 | 21 | 2 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 29 (2635) | 0 | 0.793 | n/a | 0.207 | 6 | 2 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 50 (2635) | 0 | 0.860 | n/a | 0.140 | 7 | 2 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 23 (2635) | 0 | 0.870 | n/a | 0.130 | 3 | 1 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 2259 (2635) | 1166 | 0.486 | 0.502 | 0.013 | 14 | 2 | 0.654 | 0.000, 0.174, 0.253, 0.553, 0.585 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 2272 (2635) | 0 | 0.985 | n/a | 0.015 | 34 | 2 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 1696 (2635) | 0 | 0.980 | n/a | 0.020 | 34 | 2 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | False | 1640 (2635) | 0 | 0.790 | n/a | 0.210 | 345 | 18 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | False | 101 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | False | 101 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | False | 1967 (2635) | 247 | 0.819 | 0.491 | 0.071 | 122 | 7 | 0.722 | 0.091, 0.118, 0.364, 0.376, 0.206 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | False | 1259 (2635) | 0 | 0.955 | n/a | 0.045 | 57 | 7 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | False | 1524 (2635) | 0 | 0.943 | n/a | 0.057 | 87 | 7 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | False | 661 (2635) | 0 | 0.998 | n/a | 0.002 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | False | 2075 (2635) | 0 | 0.995 | n/a | 0.005 | 11 | 1 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | False | 202 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 1324 (2635) | 0 | 0.987 | n/a | 0.013 | 17 | 2 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 1273 (2635) | 0 | 0.988 | n/a | 0.012 | 15 | 2 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 24 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 1825 (2635) | 0 | 0.980 | n/a | 0.020 | 37 | 3 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 1845 (2635) | 0 | 0.978 | n/a | 0.022 | 41 | 3 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 56 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 2048 (2635) | 0 | 0.943 | n/a | 0.057 | 117 | 5 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2416 (2635) | 0 | 0.951 | n/a | 0.049 | 118 | 5 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | False | 1722 (2635) | 0 | 0.998 | n/a | 0.002 | 4 | 2 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | False | 1553 (2635) | 0 | 0.997 | n/a | 0.003 | 5 | 2 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | False | 1491 (2635) | 0 | 0.997 | n/a | 0.003 | 5 | 2 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 1717 (2635) | 0 | 0.791 | n/a | 0.209 | 358 | 12 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 153 (2635) | 0 | 0.810 | n/a | 0.190 | 29 | 6 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 155 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 1784 (2635) | 0 | 0.979 | n/a | 0.021 | 37 | 4 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 1670 (2635) | 0 | 0.978 | n/a | 0.022 | 36 | 4 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 1691 (2635) | 0 | 0.978 | n/a | 0.022 | 37 | 4 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | False | 170 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | False | 774 (2635) | 0 | 0.997 | n/a | 0.003 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | False | 186 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 160 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 71 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 2225 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 791 (2635) | 0 | 0.980 | n/a | 0.020 | 16 | 4 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 1748 (2635) | 0 | 0.979 | n/a | 0.021 | 36 | 4 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 195 (2635) | 0 | 0.995 | n/a | 0.005 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 2015 (2635) | 0 | 0.999 | n/a | 0.001 | 3 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 2134 (2635) | 506 | 0.763 | 0.502 | 0.001 | 1 | 1 | 0.797 | 0.086, 0.451, 0.115, 0.378, 0.429 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 2022 (2635) | 0 | 0.999 | n/a | 0.001 | 3 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 1939 (2635) | 0 | 0.983 | n/a | 0.017 | 32 | 3 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 1849 (2635) | 0 | 0.983 | n/a | 0.017 | 31 | 3 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 2168 (2635) | 0 | 0.983 | n/a | 0.017 | 36 | 3 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | True | 1685 (2002) | 1077 | 0.452 | 0.570 | 0.007 | 4 | 2 | 0.901 | 0.651, 0.000, 0.064, 0.084, 0.069 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | True | 1671 (2002) | 881 | 0.529 | 0.551 | 0.043 | 34 | 6 | 0.782 | 0.013, 0.114, 0.010, 0.085, 0.322 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | True | 1471 (2002) | 1 | 0.920 | 0.460 | 0.080 | 117 | 17 | 0.854 | 0.146 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 198 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 1070 (2635) | 0 | 0.992 | n/a | 0.008 | 9 | 2 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 1369 (2635) | 154 | 0.881 | 0.496 | 0.007 | 9 | 2 | 0.537 | 0.014, 0.008, 0.076, 0.297, 0.044 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 364 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 2307 (2635) | 0 | 0.998 | n/a | 0.002 | 5 | 2 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 2053 (2635) | 0 | 0.998 | n/a | 0.002 | 5 | 2 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | False | 1929 (2635) | 0 | 0.905 | n/a | 0.095 | 183 | 12 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | False | 89 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | False | 131 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | False | 2068 (2635) | 1444 | 0.324 | 0.502 | 0.050 | 31 | 4 | 0.738 | 0.367, 0.215, 0.325, 0.218, 0.298 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | False | 1545 (2635) | 0 | 0.950 | n/a | 0.050 | 77 | 11 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | False | 1643 (2635) | 0 | 0.962 | n/a | 0.038 | 63 | 11 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | False | 862 (2635) | 0 | 0.991 | n/a | 0.009 | 8 | 3 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | False | 1097 (2635) | 0 | 0.989 | n/a | 0.011 | 12 | 3 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | False | 324 (2635) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 234 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 25 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 2211 (2635) | 797 | 0.645 | 0.510 | 0.004 | 6 | 1 | 0.673 | 0.022, 0.304, 0.176, 0.047, 0.083 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 43 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 2250 (2635) | 1703 | 0.254 | 0.507 | 0.000 | 0 | 0 | 0.904 | 0.503, 0.890, 0.026, 0.848, 0.276 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 57 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 2062 (2635) | 0 | 0.967 | n/a | 0.033 | 69 | 5 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2414 (2635) | 793 | 0.643 | 0.478 | 0.043 | 70 | 5 | 0.389 | 0.086, 0.752, 0.873, 0.608, 0.134 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | False | 1373 (2635) | 0 | 0.972 | n/a | 0.028 | 38 | 3 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | False | 1395 (2635) | 0 | 0.973 | n/a | 0.027 | 38 | 3 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | False | 1430 (2635) | 0 | 0.973 | n/a | 0.027 | 38 | 3 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 958 (1076) | 0 | 0.660 | n/a | 0.340 | 326 | 91 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 385 (483) | 1 | 0.945 | 0.474 | 0.052 | 20 | 3 | 0.940 | 0.060 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 339 (387) | 1 | 0.799 | 0.899 | 0.201 | 68 | 7 | 0.956 | 0.044 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 379 (392) | 1 | 0.807 | 0.903 | 0.193 | 73 | 13 | 0.873 | 0.127 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | False | 963 (1076) | 0 | 0.863 | n/a | 0.137 | 132 | 16 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 431 (548) | 1 | 0.998 | 0.500 | 0.000 | 0 | 0 | 0.649 | 0.351 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 580 (625) | 1 | 0.893 | 0.447 | 0.105 | 61 | 5 | 0.613 | 0.387 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 1067 (1076) | 0 | 0.987 | n/a | 0.013 | 14 | 1 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | True | 330 (376) | 1 | 0.873 | 0.438 | 0.125 | 41 | 15 | 0.739 | 0.261 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | False | 433 (1076) | 0 | 0.628 | n/a | 0.372 | 161 | 25 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | False | 1076 (1076) | 0 | 0.749 | n/a | 0.251 | 270 | 70 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | False | 848 (1076) | 0 | 0.379 | n/a | 0.621 | 527 | 53 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | False | 1076 (1076) | 0 | 0.695 | n/a | 0.305 | 328 | 101 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | False | 1076 (1076) | 0 | 0.699 | n/a | 0.301 | 324 | 23 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | False | 1000 (1076) | 0 | 0.896 | n/a | 0.104 | 104 | 12 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | False | 1076 (1076) | 0 | 0.741 | n/a | 0.259 | 279 | 53 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | False | 768 (1076) | 0 | 0.638 | n/a | 0.362 | 278 | 36 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | False | 1025 (1076) | 0 | 0.224 | n/a | 0.776 | 795 | 101 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | False | 1041 (1076) | 0 | 0.762 | n/a | 0.238 | 248 | 107 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | False | 985 (1076) | 0 | 0.738 | n/a | 0.262 | 258 | 21 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | True | 502 (539) | 1 | 0.398 | 0.699 | 0.603 | 302 | 77 | 0.523 | 0.477 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | False | 967 (1076) | 0 | 0.799 | n/a | 0.201 | 194 | 17 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | True | 420 (523) | 1 | 0.838 | 0.919 | 0.162 | 68 | 13 | 0.955 | 0.045 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | False | 783 (1076) | 0 | 0.215 | n/a | 0.785 | 615 | 140 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | False | 1031 (1076) | 0 | 0.735 | n/a | 0.265 | 273 | 47 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | False | 461 (1076) | 0 | 0.508 | n/a | 0.492 | 227 | 17 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | True | 417 (420) | 1 | 0.782 | 0.392 | 0.216 | 90 | 16 | 0.625 | 0.375 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | False | 1076 (1076) | 0 | 0.451 | n/a | 0.549 | 591 | 346 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | False | 952 (1076) | 0 | 0.812 | n/a | 0.188 | 179 | 42 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | True | 378 (496) | 1 | 0.971 | 0.487 | 0.027 | 10 | 2 | 0.690 | 0.310 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | False | 642 (1076) | 0 | 0.766 | n/a | 0.234 | 150 | 24 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | False | 972 (1076) | 0 | 0.812 | n/a | 0.188 | 183 | 13 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | True | 450 (450) | 1 | 0.582 | 0.292 | 0.416 | 187 | 19 | 0.296 | 0.704 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | True | 333 (355) | 1 | 0.865 | 0.932 | 0.136 | 45 | 6 | 0.982 | 0.018 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | False | 990 (1076) | 0 | 0.863 | n/a | 0.137 | 136 | 10 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | False | 1076 (1076) | 0 | 0.558 | n/a | 0.442 | 476 | 113 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | True | 280 (373) | 1 | 0.850 | 0.925 | 0.151 | 42 | 6 | 0.996 | 0.004 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | False | 1036 (1076) | 0 | 0.432 | n/a | 0.568 | 588 | 109 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | False | 1029 (1076) | 0 | 0.500 | n/a | 0.500 | 515 | 56 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | False | 1015 (1076) | 0 | 0.770 | n/a | 0.230 | 233 | 32 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | False | 1051 (1076) | 0 | 0.484 | n/a | 0.516 | 542 | 70 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | False | 999 (1076) | 0 | 0.639 | n/a | 0.361 | 361 | 48 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | True | 344 (463) | 1 | 0.709 | 0.854 | 0.292 | 100 | 44 | 0.741 | 0.259 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | False | 1076 (1076) | 0 | 0.492 | n/a | 0.508 | 547 | 181 | n/a | n/a |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | True | 373 (420) | 1 | 0.745 | 0.374 | 0.253 | 94 | 21 | 0.487 | 0.513 |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.976 | n/a | 0.024 | True | 2346 | 0.024 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 0.991 | n/a | 0.009 | True | 4275 | 0.009 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 0.991 | n/a | 0.009 | True | 4275 | 0.009 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.891 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.987 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.716 | 0.615 | 0.000 | False | 4998 | 0.085 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.561 | 0.581 | 0.000 | False | 4998 | 0.085 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.883 | n/a | 0.117 | True | 3909 | 0.117 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.877 | 0.484 | 0.032 | False | 4884 | 0.029 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.991 | n/a | 0.009 | True | 5109 | 0.009 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.978 | n/a | 0.022 | True | 4884 | 0.022 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 2499 | 0.001 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.926 | n/a | 0.074 | True | 3684 | 0.074 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.856 | n/a | 0.144 | True | 6765 | 0.144 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.808 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.515 | 0.549 | 0.000 | False | 3288 | 0.053 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.588 | 0.535 | 0.022 | False | 3288 | 0.053 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.965 | 0.982 | 0.035 | False | 4548 | 0.036 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.942 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.988 | n/a | 0.012 | True | 3522 | 0.012 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.463 | 0.510 | 0.000 | False | 6663 | 0.011 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.989 | n/a | 0.011 | True | 6663 | 0.011 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.991 | n/a | 0.009 | True | 6663 | 0.009 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.698 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.354 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.699 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 0.997 | n/a | 0.003 | True | 4806 | 0.003 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 0.997 | n/a | 0.003 | True | 4806 | 0.003 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 0.997 | n/a | 0.003 | True | 4806 | 0.003 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.710 | n/a | 0.290 | True | 384 | 0.290 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.897 | 0.948 | 0.104 | False | 924 | 0.106 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.837 | 0.918 | 0.164 | False | 969 | 0.166 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.910 | n/a | 0.090 | True | 393 | 0.090 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.984 | 0.493 | 0.014 | False | 147 | 0.014 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.947 | 0.475 | 0.051 | False | 912 | 0.051 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.838 | n/a | 0.162 | True | 639 | 0.162 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.813 | n/a | 0.187 | True | 192 | 0.187 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.458 | n/a | 0.542 | True | 420 | 0.542 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.788 | n/a | 0.212 | True | 1557 | 0.212 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.761 | n/a | 0.239 | True | 69 | 0.239 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.960 | n/a | 0.040 | True | 1101 | 0.040 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.783 | n/a | 0.217 | True | 753 | 0.217 |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | 0.617 | n/a | 0.383 | True | 1551 | 0.383 |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | 0.209 | n/a | 0.791 | True | 381 | 0.791 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.849 | n/a | 0.151 | True | 2367 | 0.151 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.744 | n/a | 0.256 | True | 381 | 0.256 |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | 0.436 | 0.717 | 0.565 | False | 438 | 0.566 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | 0.896 | n/a | 0.104 | True | 726 | 0.104 |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | 0.939 | 0.969 | 0.061 | False | 726 | 0.063 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | 0.104 | n/a | 0.896 | True | 231 | 0.896 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.760 | n/a | 0.240 | True | 1461 | 0.240 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.261 | n/a | 0.739 | True | 549 | 0.739 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.893 | 0.447 | 0.105 | False | 285 | 0.105 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.494 | n/a | 0.506 | True | 414 | 0.506 |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | 0.854 | n/a | 0.146 | True | 405 | 0.146 |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | 0.492 | n/a | 0.508 | True | 924 | 0.508 |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | 0.902 | n/a | 0.098 | True | 846 | 0.098 |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | 0.633 | 0.317 | 0.365 | False | 84 | 0.364 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | 0.918 | 0.959 | 0.082 | False | 426 | 0.085 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | 0.964 | n/a | 0.036 | True | 1179 | 0.036 |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | 0.545 | n/a | 0.455 | True | 957 | 0.455 |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | 0.965 | 0.484 | 0.032 | False | 936 | 0.032 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | 0.405 | n/a | 0.595 | True | 390 | 0.595 |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | 0.507 | n/a | 0.493 | True | 624 | 0.493 |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | 0.791 | n/a | 0.209 | True | 495 | 0.209 |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | 0.467 | n/a | 0.533 | True | 783 | 0.533 |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | 0.674 | n/a | 0.326 | True | 696 | 0.326 |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | 0.801 | 0.402 | 0.197 | False | 606 | 0.197 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | 0.510 | n/a | 0.490 | True | 108 | 0.490 |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | 0.843 | 0.422 | 0.155 | False | 630 | 0.155 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | True | 2379 | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | True | 2379 | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.995 | n/a | 0.005 | True | 1 | 0.005 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | 7821 | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.740 | 0.498 | 0.007 | False | 2682 | 0.006 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 0.965 | n/a | 0.035 | True | 2022 | 0.035 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 0.965 | n/a | 0.035 | True | 2022 | 0.035 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.994 | n/a | 0.006 | True | 4137 | 0.006 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.887 | 0.501 | 0.006 | False | 4137 | 0.006 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 0.994 | n/a | 0.006 | True | 4137 | 0.006 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.983 | n/a | 0.017 | True | 1962 | 0.017 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.983 | n/a | 0.017 | True | 1962 | 0.017 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.988 | n/a | 0.012 | True | 1962 | 0.012 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | True | 2832 | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.987 | 0.500 | 0.001 | False | 2784 | 0.001 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | True | 2832 | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | True | 7029 | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | True | 7029 | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | True | 7029 | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.694 | 0.594 | 0.026 | False | 1749 | 0.095 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.556 | 0.576 | 0.015 | False | 2550 | 0.095 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.992 | n/a | 0.008 | True | 2550 | 0.008 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 0.973 | n/a | 0.027 | True | 7626 | 0.027 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 0.997 | n/a | 0.003 | True | 7602 | 0.003 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 7635 | 0.001 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.560 | 0.504 | 0.010 | False | 3561 | 0.013 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.987 | n/a | 0.013 | True | 3561 | 0.013 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 0.987 | n/a | 0.013 | True | 3561 | 0.013 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.869 | n/a | 0.131 | True | 3834 | 0.131 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.865 | 0.501 | 0.051 | False | 2400 | 0.051 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.978 | n/a | 0.022 | True | 2400 | 0.022 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.967 | n/a | 0.033 | True | 2400 | 0.033 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | True | 2688 | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 0.996 | n/a | 0.004 | True | 2688 | 0.004 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 0.994 | n/a | 0.006 | True | 6015 | 0.006 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 0.994 | n/a | 0.006 | True | 6015 | 0.006 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.986 | n/a | 0.014 | True | 2469 | 0.014 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.984 | n/a | 0.016 | True | 2469 | 0.016 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 0.956 | n/a | 0.044 | True | 1866 | 0.044 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.955 | n/a | 0.045 | True | 1701 | 0.045 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 0.998 | n/a | 0.002 | True | 2538 | 0.002 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 2538 | 0.002 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 0.998 | n/a | 0.002 | True | 2538 | 0.002 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.864 | n/a | 0.136 | True | 3660 | 0.136 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.860 | n/a | 0.140 | True | 6759 | 0.140 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.986 | n/a | 0.014 | True | 2907 | 0.014 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 0.986 | n/a | 0.014 | True | 2907 | 0.014 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 0.986 | n/a | 0.014 | True | 2907 | 0.014 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 0.999 | n/a | 0.001 | True | 5574 | 0.001 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 2811 | 0.001 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 0.994 | n/a | 0.006 | True | 3480 | 0.006 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 0.986 | n/a | 0.014 | True | 3480 | 0.014 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | True | 4353 | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 0.999 | n/a | 0.001 | True | 5592 | 0.001 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.808 | 0.502 | 0.000 | False | 5592 | 0.001 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 5592 | 0.001 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.988 | n/a | 0.012 | True | 4269 | 0.012 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.988 | n/a | 0.012 | True | 4269 | 0.012 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 0.986 | n/a | 0.014 | True | 4269 | 0.014 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.539 | 0.571 | 0.004 | False | 2487 | 0.081 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.607 | 0.557 | 0.030 | False | 2487 | 0.081 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.941 | 0.471 | 0.058 | False | 2487 | 0.058 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.997 | n/a | 0.003 | True | 4404 | 0.003 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.938 | 0.498 | 0.004 | False | 4404 | 0.003 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 4743 | 0.002 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 0.998 | n/a | 0.002 | True | 4743 | 0.002 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.931 | n/a | 0.069 | True | 2565 | 0.069 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.469 | 0.514 | 0.026 | False | 2838 | 0.041 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.971 | n/a | 0.029 | True | 4161 | 0.029 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.976 | n/a | 0.024 | True | 2838 | 0.024 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 0.997 | n/a | 0.003 | True | 5703 | 0.003 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 0.995 | n/a | 0.005 | True | 5703 | 0.005 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | True | 5904 | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.702 | 0.510 | 0.003 | False | 3255 | 0.009 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.363 | 0.507 | 0.000 | False | 3255 | 0.009 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 0.974 | n/a | 0.026 | True | 3291 | 0.026 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.672 | 0.481 | 0.038 | False | 1614 | 0.027 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 0.986 | n/a | 0.014 | True | 3918 | 0.014 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 0.986 | n/a | 0.014 | True | 3918 | 0.014 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 0.986 | n/a | 0.014 | True | 3918 | 0.014 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.697 | n/a | 0.303 | True | 354 | 0.303 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.957 | 0.479 | 0.041 | False | 294 | 0.041 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.824 | 0.912 | 0.176 | False | 138 | 0.178 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.814 | 0.907 | 0.187 | False | 276 | 0.189 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.877 | n/a | 0.123 | True | 351 | 0.123 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.901 | 0.451 | 0.098 | False | 135 | 0.098 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.987 | n/a | 0.013 | True | 261 | 0.013 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.888 | 0.445 | 0.109 | False | 255 | 0.109 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.725 | n/a | 0.275 | True | 183 | 0.275 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.749 | n/a | 0.251 | True | 153 | 0.251 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.298 | n/a | 0.702 | True | 21 | 0.702 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.695 | n/a | 0.305 | True | 258 | 0.305 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.699 | n/a | 0.301 | True | 9 | 0.301 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.903 | n/a | 0.097 | True | 207 | 0.097 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.741 | n/a | 0.259 | True | 36 | 0.259 |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | 0.625 | n/a | 0.375 | True | 528 | 0.375 |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | 0.261 | n/a | 0.739 | True | 312 | 0.739 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.770 | n/a | 0.230 | True | 141 | 0.230 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.745 | n/a | 0.255 | True | 228 | 0.255 |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | 0.440 | 0.719 | 0.561 | False | 309 | 0.562 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | 0.820 | n/a | 0.180 | True | 336 | 0.180 |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | 0.870 | 0.935 | 0.130 | False | 318 | 0.132 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | 0.156 | n/a | 0.844 | True | 171 | 0.844 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.746 | n/a | 0.254 | True | 294 | 0.254 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.257 | n/a | 0.743 | True | 129 | 0.743 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.776 | 0.389 | 0.222 | False | 1 | 0.221 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.451 | n/a | 0.549 | True | 6 | 0.549 |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | 0.834 | n/a | 0.166 | True | 372 | 0.166 |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | 0.978 | 0.490 | 0.020 | False | 354 | 0.020 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | 0.861 | n/a | 0.139 | True | 426 | 0.139 |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | 0.830 | n/a | 0.170 | True | 210 | 0.170 |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | 0.582 | 0.292 | 0.416 | False | 18 | 0.416 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | 0.873 | 0.936 | 0.127 | False | 270 | 0.130 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | 0.874 | n/a | 0.126 | True | 216 | 0.126 |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | 0.558 | n/a | 0.442 | True | 117 | 0.442 |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | 0.887 | 0.944 | 0.113 | False | 495 | 0.115 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | 0.454 | n/a | 0.546 | True | 360 | 0.546 |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | 0.521 | n/a | 0.479 | True | 168 | 0.479 |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | 0.783 | n/a | 0.217 | True | 204 | 0.217 |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | 0.496 | n/a | 0.504 | True | 240 | 0.504 |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | 0.664 | n/a | 0.336 | True | 351 | 0.336 |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | 0.784 | 0.892 | 0.216 | False | 390 | 0.218 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | 0.492 | n/a | 0.508 | True | 102 | 0.508 |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | 0.774 | 0.388 | 0.224 | False | 321 | 0.224 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.976 | n/a | 0.024 | True | 2352 | 0.024 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 0.992 | n/a | 0.008 | True | 4281 | 0.008 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 0.992 | n/a | 0.008 | True | 4281 | 0.008 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.891 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.987 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.688 | 0.578 | 0.000 | False | 5811 | 0.057 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.533 | 0.555 | 0.000 | False | 5811 | 0.057 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.911 | n/a | 0.089 | True | 3978 | 0.089 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.900 | 0.496 | 0.007 | False | 5115 | 0.006 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.994 | n/a | 0.006 | True | 5115 | 0.006 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.994 | n/a | 0.006 | True | 5115 | 0.006 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.961 | n/a | 0.039 | True | 6468 | 0.039 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.868 | n/a | 0.132 | True | 6864 | 0.132 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.808 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.477 | 0.514 | 0.000 | False | 3294 | 0.015 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.552 | 0.494 | 0.021 | False | 3294 | 0.015 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.942 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.993 | n/a | 0.007 | True | 7086 | 0.007 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.465 | 0.512 | 0.000 | False | 6669 | 0.013 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.987 | n/a | 0.013 | True | 6669 | 0.013 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.987 | n/a | 0.013 | True | 6669 | 0.013 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.698 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.354 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.699 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.710 | n/a | 0.290 | True | 390 | 0.290 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.920 | 0.960 | 0.080 | False | 930 | 0.083 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.832 | 0.916 | 0.169 | False | 975 | 0.171 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.952 | n/a | 0.048 | True | 651 | 0.048 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.990 | 0.496 | 0.008 | False | 621 | 0.008 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.923 | 0.463 | 0.075 | False | 918 | 0.074 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.881 | n/a | 0.119 | True | 735 | 0.119 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.811 | n/a | 0.189 | True | 516 | 0.189 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.462 | n/a | 0.538 | True | 426 | 0.538 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.826 | n/a | 0.174 | True | 1563 | 0.174 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.796 | n/a | 0.204 | True | 75 | 0.204 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.970 | n/a | 0.030 | True | 1623 | 0.030 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.799 | n/a | 0.201 | True | 1002 | 0.201 |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | 0.620 | n/a | 0.380 | True | 1557 | 0.380 |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | 0.231 | n/a | 0.769 | True | 594 | 0.769 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.837 | n/a | 0.163 | True | 2373 | 0.163 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.743 | n/a | 0.257 | True | 768 | 0.257 |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | 0.371 | 0.685 | 0.630 | False | 444 | 0.631 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | 0.917 | n/a | 0.083 | True | 2118 | 0.083 |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | 0.948 | 0.974 | 0.052 | False | 852 | 0.054 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | 0.104 | n/a | 0.896 | True | 336 | 0.896 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.759 | n/a | 0.241 | True | 1488 | 0.241 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.211 | n/a | 0.789 | True | 555 | 0.789 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.931 | 0.467 | 0.067 | False | 291 | 0.067 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.539 | n/a | 0.461 | True | 588 | 0.461 |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | 0.875 | n/a | 0.125 | True | 753 | 0.125 |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | 0.903 | n/a | 0.097 | True | 1071 | 0.097 |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | 0.912 | n/a | 0.088 | True | 852 | 0.088 |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | 0.604 | 0.303 | 0.394 | False | 90 | 0.393 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | 0.921 | 0.462 | 0.076 | False | 432 | 0.076 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | 0.554 | n/a | 0.446 | True | 963 | 0.446 |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | 0.398 | n/a | 0.602 | True | 396 | 0.602 |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | 0.515 | n/a | 0.485 | True | 651 | 0.485 |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | 0.754 | n/a | 0.246 | True | 501 | 0.246 |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | 0.449 | n/a | 0.551 | True | 789 | 0.551 |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | 0.688 | n/a | 0.312 | True | 1761 | 0.312 |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | 0.810 | 0.406 | 0.188 | False | 630 | 0.188 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | 0.555 | n/a | 0.445 | True | 417 | 0.445 |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | 0.807 | 0.405 | 0.191 | False | 690 | 0.190 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | on | 7836 | 23 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | on | 5886 | 673 | 0 | 123 / 369 | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | on | 7047 | 286 | 0 | 5 / 15 | MISSED (never within the truth stretch) |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 7806 | 33 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | on | 4989 | 972 | 1 | 1 / 3 (ALREADY in new state before: not a detection) | 3 / 9 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | on | 3759 | 1382 | 0 | 7 / 21 | 413 / 1239 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | on | 4407 | 1166 | 0 | 0 / 0 | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | on | 7164 | 247 | 0 | 22 / 66 | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 6387 | 506 | 0 | 246 / 738 | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | on | 2775 | 1077 | 0 | 1 / 3 | 171 / 513 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | on | 3363 | 881 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | on | 6002 | 1 | 1 | MISSED (never within the truth stretch) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | on | 7443 | 154 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | on | 3573 | 1444 | 0 | 196 / 588 | 1030 / 3090 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | on | 5514 | 797 | 0 | 102 / 306 | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | on | 2796 | 1703 | 0 | 153 / 459 | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | on | 5526 | 793 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | on | 1125 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | on | 1612 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | on | 1564 | 1 | 0 | 0 / 0 | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | on | 1255 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | on | 1484 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | on | 1346 | 1 | 1 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | on | 1060 | 1 | 0 | 0 / 0 | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | on | 1115 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | MISSED (never within the truth stretch) |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | on | 1384 | 1 | 0 | 0 / 0 | MISSED (never within the truth stretch) |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | on | 1256 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
