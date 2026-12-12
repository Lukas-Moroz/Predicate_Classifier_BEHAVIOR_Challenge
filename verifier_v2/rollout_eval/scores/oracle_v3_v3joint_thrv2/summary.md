# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt', 'config_id': 'A_mlp256_do0.5_wd0.01_ep20', 'train_rows': 'pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1', 'n_train_rows': 88631, 'threshold_rule_v2': {'inside': {'threshold_logit': -0.06001526117324829, 'old_threshold_logit': -0.4298761487007141, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.17966993177573656, 'n_pool': 26237, 'folds': [50, 54, 62, 67, 70, 91], 'macro_ba_new': 0.6874102254490895, 'macro_ba_at_old': 0.6866681613498947, 'pred_pos_rate_new': 0.27930022487327055, 'pred_pos_rate_old': 0.29382170217631587, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'open': {'threshold_logit': -4.387665271759033, 'old_threshold_logit': -5.616735458374023, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.3466774280333602, 'n_pool': 55755, 'folds': [2, 8, 25, 67, 70], 'macro_ba_new': 0.715377583717311, 'macro_ba_at_old': 0.7132906387829889, 'pred_pos_rate_new': 0.420159626939288, 'pred_pos_rate_old': 0.48469195587839653, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'toggled_on': {'threshold_logit': -6.225625514984131, 'old_threshold_logit': -11.834922790527344, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.137219460762163, 'n_pool': 6639, 'folds': [0, 70, 77], 'macro_ba_new': 0.6019432492335798, 'macro_ba_at_old': 0.6609861948939034, 'pred_pos_rate_new': 0.23331827082391932, 'pred_pos_rate_old': 0.6288597680373551, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}}}`; thresholds (logit): {"inside": -0.06, "open": -4.388, "toggled_on": -6.226}; rows with feature 159640/355678 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 34489 | 15 | 34474 | 0.304 | 0.518 | 0.733 | 0.696 | 0.566 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 124204 | 11313 | 112891 | 0.899 | 0.545 | 0.113 | 0.023 | 0.706 |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 752 | 0 | 752 | 1.000 | n/a | n/a | 0.000 | n/a |
| 25 | open | TRAINED task (OPEN training task 25, demos; new instance) | 195 | 0 | 195 | 0.841 | n/a | n/a | 0.159 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 195 (6536) | 0 | 0.841 | n/a | 0.159 | 31 | 10 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 415 (2635) | 23 | 0.935 | 0.515 | 0.013 | 5 | 2 | 0.865 | 0.153, 0.048, 0.181, 0.084, 0.059 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 2164 (2635) | 664 | 0.692 | 0.500 | 0.002 | 3 | 1 | 0.352 | 0.453, 0.275, 0.263, 0.351, 0.321 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 288 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 2269 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 2079 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 1109 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 2286 (2635) | 0 | 0.873 | n/a | 0.127 | 290 | 126 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 2250 (2635) | 286 | 0.797 | 0.493 | 0.099 | 194 | 64 | 0.496 | 0.011, 0.053, 0.005, 0.060, 0.029 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 2181 (2635) | 0 | 0.987 | n/a | 0.013 | 28 | 4 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 2326 (2635) | 0 | 0.966 | n/a | 0.034 | 78 | 8 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 2304 (2635) | 0 | 0.950 | n/a | 0.050 | 115 | 5 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1609 (2635) | 0 | 0.996 | n/a | 0.004 | 7 | 1 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 277 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 175 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 163 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 1719 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 1774 (2635) | 33 | 0.981 | 0.500 | 0.000 | 0 | 0 | 0.798 | 0.034, 0.619, 0.114, 0.200, 0.303 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 1724 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 112 (2635) | 0 | 0.938 | n/a | 0.062 | 7 | 4 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 338 (2635) | 0 | 0.988 | n/a | 0.012 | 4 | 3 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 331 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 1622 (2635) | 580 | 0.805 | 0.737 | 0.025 | 26 | 11 | 0.904 | 0.004, 0.008, 0.020, 0.002, 0.029 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 1608 (2635) | 958 | 0.628 | 0.685 | 0.018 | 12 | 4 | 0.941 | 0.028, 0.028, 0.055, 0.052, 0.035 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 658 (2635) | 0 | 0.951 | n/a | 0.049 | 32 | 5 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 29 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 50 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 23 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 2259 (2635) | 1166 | 0.478 | 0.493 | 0.035 | 38 | 10 | 0.858 | 0.038, 0.014, 0.051, 0.076, 0.054 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 2272 (2635) | 0 | 0.969 | n/a | 0.031 | 71 | 13 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 1696 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | False | 1640 (2635) | 0 | 0.911 | n/a | 0.089 | 146 | 93 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | False | 101 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | False | 101 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | False | 1967 (2635) | 247 | 0.853 | 0.562 | 0.049 | 85 | 20 | 0.715 | 0.011, 0.013, 0.174, 0.227, 0.109 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | False | 1259 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | False | 1524 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | False | 661 (2635) | 0 | 0.995 | n/a | 0.005 | 3 | 1 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | False | 2075 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | False | 202 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 1324 (2635) | 0 | 0.971 | n/a | 0.029 | 39 | 3 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 1273 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 24 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 1825 (2635) | 0 | 0.974 | n/a | 0.026 | 48 | 6 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 1845 (2635) | 0 | 0.924 | n/a | 0.076 | 140 | 26 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 56 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 2048 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2416 (2635) | 0 | 0.909 | n/a | 0.091 | 221 | 37 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | False | 1722 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | False | 1553 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | False | 1491 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 1717 (2635) | 0 | 0.888 | n/a | 0.112 | 193 | 15 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 153 (2635) | 0 | 0.856 | n/a | 0.144 | 22 | 8 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 155 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 1784 (2635) | 0 | 0.901 | n/a | 0.099 | 176 | 85 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 1670 (2635) | 0 | 0.957 | n/a | 0.043 | 72 | 14 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 1691 (2635) | 0 | 0.959 | n/a | 0.041 | 70 | 13 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | False | 170 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | False | 774 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | False | 186 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 160 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 71 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 2225 (2635) | 0 | 0.996 | n/a | 0.004 | 10 | 4 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 791 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 1748 (2635) | 0 | 0.945 | n/a | 0.055 | 96 | 9 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 195 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 2015 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 2134 (2635) | 506 | 0.761 | 0.500 | 0.003 | 5 | 1 | 0.478 | 0.128, 0.128, 0.265, 0.101, 0.193 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 2022 (2635) | 0 | 0.990 | n/a | 0.010 | 20 | 12 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 1939 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 1849 (2635) | 0 | 0.998 | n/a | 0.002 | 4 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 2168 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | True | 1685 (2002) | 1077 | 0.494 | 0.604 | 0.000 | 0 | 0 | 0.885 | 0.007, 0.013, 0.018, 0.044, 0.013 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | True | 1671 (2002) | 881 | 0.591 | 0.611 | 0.018 | 14 | 3 | 0.694 | 0.051, 0.029, 0.189, 0.006, 0.010 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | True | 1471 (2002) | 1 | 0.888 | 0.944 | 0.112 | 165 | 86 | 0.945 | 0.055 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 198 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 1070 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 1369 (2635) | 154 | 0.883 | 0.506 | 0.007 | 9 | 1 | 0.596 | 0.118, 0.070, 0.379, 0.177, 0.180 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 364 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 2307 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 2053 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | False | 1929 (2635) | 0 | 0.980 | n/a | 0.020 | 38 | 3 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | False | 89 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | False | 131 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | False | 2068 (2635) | 1444 | 0.325 | 0.511 | 0.021 | 13 | 6 | 0.741 | 0.000, 0.099, 0.006, 0.071, 0.014 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | False | 1545 (2635) | 0 | 0.975 | n/a | 0.025 | 39 | 10 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | False | 1643 (2635) | 0 | 0.992 | n/a | 0.008 | 13 | 3 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | False | 862 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | False | 1097 (2635) | 0 | 0.996 | n/a | 0.004 | 4 | 3 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | False | 324 (2635) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 234 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 25 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 2211 (2635) | 797 | 0.640 | 0.503 | 0.005 | 7 | 1 | 0.674 | 0.066, 0.067, 0.012, 0.075, 0.033 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 43 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 2250 (2635) | 1703 | 0.250 | 0.505 | 0.000 | 0 | 0 | 0.680 | 0.768, 0.751, 0.576, 0.682, 0.446 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 57 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 2062 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2414 (2635) | 793 | 0.670 | 0.499 | 0.002 | 4 | 1 | 0.464 | 0.274, 0.227, 0.157, 0.271, 0.031 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | False | 1373 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | False | 1395 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | False | 1430 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 1 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 958 (1076) | 0 | 0.332 | n/a | 0.668 | 640 | 310 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 385 (483) | 1 | 0.423 | 0.711 | 0.578 | 222 | 74 | 0.513 | 0.487 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 339 (387) | 1 | 0.327 | 0.663 | 0.675 | 228 | 139 | 0.787 | 0.213 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 379 (392) | 1 | 0.277 | 0.638 | 0.725 | 274 | 100 | 0.960 | 0.040 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | False | 963 (1076) | 0 | 0.207 | n/a | 0.793 | 764 | 107 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 431 (548) | 1 | 0.592 | 0.297 | 0.407 | 175 | 89 | 0.191 | 0.809 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 580 (625) | 1 | 0.241 | 0.620 | 0.760 | 440 | 277 | 0.539 | 0.461 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 1067 (1076) | 0 | 0.405 | n/a | 0.595 | 635 | 218 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | True | 330 (376) | 1 | 0.688 | 0.843 | 0.313 | 103 | 29 | 0.948 | 0.052 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | False | 433 (1076) | 0 | 0.201 | n/a | 0.799 | 346 | 258 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | False | 1076 (1076) | 0 | 0.304 | n/a | 0.696 | 749 | 139 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | False | 848 (1076) | 0 | 0.142 | n/a | 0.858 | 728 | 130 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | False | 1076 (1076) | 0 | 0.512 | n/a | 0.488 | 525 | 134 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | False | 1076 (1076) | 0 | 0.167 | n/a | 0.833 | 896 | 124 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | False | 1000 (1076) | 0 | 0.334 | n/a | 0.666 | 666 | 240 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | False | 1076 (1076) | 0 | 0.378 | n/a | 0.622 | 669 | 336 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | False | 768 (1076) | 0 | 0.585 | n/a | 0.415 | 319 | 107 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | False | 1025 (1076) | 0 | 0.181 | n/a | 0.819 | 839 | 159 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | False | 1041 (1076) | 0 | 0.515 | n/a | 0.485 | 505 | 93 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | False | 985 (1076) | 0 | 0.473 | n/a | 0.527 | 519 | 85 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | True | 502 (539) | 1 | 0.145 | 0.572 | 0.856 | 429 | 171 | 0.673 | 0.327 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | False | 967 (1076) | 0 | 0.176 | n/a | 0.824 | 797 | 282 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | True | 420 (523) | 1 | 0.338 | 0.668 | 0.663 | 278 | 94 | 0.761 | 0.239 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | False | 783 (1076) | 0 | 0.034 | n/a | 0.966 | 756 | 526 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | False | 1031 (1076) | 0 | 0.407 | n/a | 0.593 | 611 | 131 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | False | 461 (1076) | 0 | 0.115 | n/a | 0.885 | 408 | 336 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | True | 417 (420) | 1 | 0.496 | 0.249 | 0.502 | 209 | 38 | 0.142 | 0.858 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | False | 1076 (1076) | 0 | 0.106 | n/a | 0.894 | 962 | 457 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | False | 952 (1076) | 0 | 0.524 | n/a | 0.476 | 453 | 196 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | True | 378 (496) | 1 | 0.254 | 0.127 | 0.745 | 281 | 152 | 0.172 | 0.828 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | False | 642 (1076) | 0 | 0.436 | n/a | 0.564 | 362 | 193 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | False | 972 (1076) | 0 | 0.138 | n/a | 0.862 | 838 | 506 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | True | 450 (450) | 1 | 0.104 | 0.052 | 0.895 | 402 | 161 | 0.016 | 0.984 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | True | 333 (355) | 1 | 0.318 | 0.658 | 0.684 | 227 | 130 | 1.000 | 0.000 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | False | 990 (1076) | 0 | 0.166 | n/a | 0.834 | 826 | 270 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | False | 1076 (1076) | 0 | 0.130 | n/a | 0.870 | 936 | 734 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | True | 280 (373) | 1 | 0.493 | 0.746 | 0.509 | 142 | 56 | 0.925 | 0.075 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | False | 1036 (1076) | 0 | 0.084 | n/a | 0.916 | 949 | 425 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | False | 1029 (1076) | 0 | 0.603 | n/a | 0.397 | 408 | 47 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | False | 1015 (1076) | 0 | 0.686 | n/a | 0.314 | 319 | 106 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | False | 1051 (1076) | 0 | 0.217 | n/a | 0.783 | 823 | 272 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | False | 999 (1076) | 0 | 0.189 | n/a | 0.811 | 810 | 264 | n/a | n/a |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | True | 344 (463) | 1 | 0.209 | 0.603 | 0.793 | 272 | 156 | 1.000 | 0.000 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | False | 1076 (1076) | 0 | 0.025 | n/a | 0.975 | 1049 | 277 | n/a | n/a |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | True | 373 (420) | 1 | 0.416 | 0.707 | 0.586 | 218 | 86 | 0.753 | 0.247 |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.975 | n/a | 0.025 | True | 2256 | 0.025 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.912 | n/a | 0.088 | True | 3006 | 0.088 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.839 | 0.509 | 0.069 | False | 6558 | 0.071 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.980 | n/a | 0.020 | True | 4362 | 0.020 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.980 | n/a | 0.020 | True | 7062 | 0.020 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.744 | 0.655 | 0.005 | False | 4962 | 0.120 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.609 | 0.628 | 0.000 | False | 4146 | 0.134 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.550 | 0.493 | 0.014 | False | 4275 | 0.008 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.995 | n/a | 0.005 | True | 4296 | 0.005 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.951 | n/a | 0.049 | True | 5205 | 0.049 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.890 | 0.496 | 0.019 | False | 5214 | 0.019 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.932 | n/a | 0.068 | True | 7125 | 0.068 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.950 | n/a | 0.050 | True | 7512 | 0.050 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.961 | n/a | 0.039 | True | 7593 | 0.039 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.857 | n/a | 0.143 | True | 6768 | 0.143 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.728 | n/a | 0.272 | True | 5757 | 0.272 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 0.971 | n/a | 0.029 | True | 5802 | 0.029 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 0.963 | n/a | 0.037 | True | 5805 | 0.037 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 0.987 | n/a | 0.013 | True | 4968 | 0.013 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.808 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 0.994 | n/a | 0.006 | True | 7113 | 0.006 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.543 | 0.575 | 0.000 | False | 5520 | 0.081 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.641 | 0.592 | 0.000 | False | 5520 | 0.081 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.934 | 0.967 | 0.066 | False | 5607 | 0.066 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.942 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.476 | 0.522 | 0.003 | False | 3561 | 0.027 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.498 | n/a | 0.502 | True | 360 | 0.502 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.623 | 0.312 | 0.376 | False | 429 | 0.375 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.411 | 0.705 | 0.591 | False | 156 | 0.592 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.265 | 0.632 | 0.737 | False | 150 | 0.737 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.258 | n/a | 0.742 | True | 345 | 0.742 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.684 | 0.343 | 0.314 | False | 441 | 0.314 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.304 | 0.651 | 0.697 | False | 147 | 0.698 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.420 | n/a | 0.580 | True | 168 | 0.580 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.766 | 0.883 | 0.235 | False | 357 | 0.237 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.226 | n/a | 0.774 | True | 255 | 0.774 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.302 | n/a | 0.698 | True | 174 | 0.698 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.281 | n/a | 0.719 | True | 132 | 0.719 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.532 | n/a | 0.468 | True | 366 | 0.468 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.132 | n/a | 0.868 | True | 6 | 0.868 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.343 | n/a | 0.657 | True | 315 | 0.657 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.383 | n/a | 0.617 | True | 342 | 0.617 |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | 0.687 | n/a | 0.313 | True | 1455 | 0.313 |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | 0.192 | n/a | 0.808 | True | 342 | 0.808 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.499 | n/a | 0.501 | True | 240 | 0.501 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.493 | n/a | 0.507 | True | 375 | 0.507 |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | 0.195 | 0.597 | 0.807 | False | 312 | 0.807 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | 0.245 | n/a | 0.755 | True | 681 | 0.755 |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | 0.440 | 0.719 | 0.561 | False | 651 | 0.562 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | 0.011 | n/a | 0.989 | True | 6 | 0.989 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.455 | n/a | 0.545 | True | 969 | 0.545 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.075 | n/a | 0.925 | True | 147 | 0.925 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.483 | 0.242 | 0.516 | False | 186 | 0.514 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.084 | n/a | 0.916 | True | 39 | 0.916 |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | 0.586 | n/a | 0.414 | True | 378 | 0.414 |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | 0.435 | 0.218 | 0.564 | False | 462 | 0.562 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | 0.663 | n/a | 0.337 | True | 612 | 0.337 |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | 0.176 | n/a | 0.824 | True | 168 | 0.824 |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | 0.022 | 0.510 | 0.980 | False | 6 | 0.980 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | 0.304 | 0.651 | 0.698 | False | 183 | 0.699 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | 0.246 | n/a | 0.754 | True | 753 | 0.754 |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | 0.133 | n/a | 0.867 | True | 429 | 0.867 |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | 0.654 | 0.827 | 0.347 | False | 591 | 0.349 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | 0.113 | n/a | 0.887 | True | 366 | 0.887 |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | 0.678 | n/a | 0.322 | True | 549 | 0.322 |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | 0.732 | n/a | 0.268 | True | 228 | 0.268 |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | 0.228 | n/a | 0.772 | True | 465 | 0.772 |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | 0.227 | n/a | 0.773 | True | 366 | 0.773 |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | 0.432 | 0.715 | 0.569 | False | 597 | 0.570 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | 0.002 | n/a | 0.998 | True | 6 | 0.998 |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | 0.524 | 0.761 | 0.477 | False | 351 | 0.479 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.995 | n/a | 0.005 | True | 2202 | 0.005 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.990 | 0.521 | 0.002 | False | 7722 | 0.002 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.744 | 0.500 | 0.002 | False | 4425 | 0.002 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.890 | n/a | 0.110 | True | 1587 | 0.110 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.827 | 0.501 | 0.083 | False | 1968 | 0.083 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 0.989 | n/a | 0.011 | True | 4101 | 0.011 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.970 | n/a | 0.030 | True | 2607 | 0.030 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.956 | n/a | 0.044 | True | 2676 | 0.044 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.997 | n/a | 0.003 | True | 2742 | 0.003 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.987 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 0.997 | n/a | 0.003 | True | 6978 | 0.003 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 7533 | 0.002 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.731 | 0.641 | 0.016 | False | 3630 | 0.120 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.612 | 0.630 | 0.010 | False | 3648 | 0.146 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.988 | n/a | 0.012 | True | 3579 | 0.012 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.553 | 0.498 | 0.026 | False | 4251 | 0.024 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.973 | n/a | 0.027 | True | 4260 | 0.027 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.945 | n/a | 0.055 | True | 4365 | 0.055 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.890 | 0.569 | 0.036 | False | 3954 | 0.049 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 4734 | 0.001 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 0.999 | n/a | 0.001 | True | 2214 | 0.001 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 0.985 | n/a | 0.015 | True | 6507 | 0.015 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | True | 6819 | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.982 | n/a | 0.018 | True | 7131 | 0.018 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.947 | n/a | 0.053 | True | 6054 | 0.053 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.916 | n/a | 0.084 | True | 4002 | 0.084 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | True | 4749 | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.927 | n/a | 0.073 | True | 3903 | 0.073 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.992 | n/a | 0.008 | True | 6759 | 0.008 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.933 | n/a | 0.067 | True | 2853 | 0.067 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 0.973 | n/a | 0.027 | True | 5742 | 0.027 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 0.973 | n/a | 0.027 | True | 5787 | 0.027 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 0.996 | n/a | 0.004 | True | 4458 | 0.004 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 0.964 | n/a | 0.036 | True | 4695 | 0.036 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.807 | 0.501 | 0.002 | False | 3768 | 0.003 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 0.992 | n/a | 0.008 | True | 7053 | 0.008 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.999 | n/a | 0.001 | True | 3612 | 0.001 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 3798 | 0.002 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.574 | 0.604 | 0.000 | False | 2982 | 0.112 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.658 | 0.614 | 0.012 | False | 2049 | 0.112 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.918 | 0.959 | 0.082 | False | 3504 | 0.083 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | True | 5046 | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.939 | 0.508 | 0.004 | False | 5070 | 0.005 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.986 | n/a | 0.014 | True | 4356 | 0.014 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.471 | 0.516 | 0.011 | False | 3300 | 0.028 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 0.985 | n/a | 0.015 | True | 6048 | 0.015 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.995 | n/a | 0.005 | True | 3540 | 0.005 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | True | 5235 | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 6780 | 0.002 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | True | 5235 | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.698 | 0.504 | 0.004 | False | 4320 | 0.006 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.360 | 0.505 | 0.000 | False | 3333 | 0.006 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.698 | 0.499 | 0.002 | False | 3735 | 0.002 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 7485 | 0.001 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.405 | n/a | 0.595 | True | 354 | 0.595 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.540 | 0.770 | 0.461 | False | 300 | 0.462 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.411 | 0.705 | 0.591 | False | 150 | 0.592 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.268 | 0.633 | 0.734 | False | 21 | 0.735 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.290 | n/a | 0.710 | True | 339 | 0.710 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.679 | 0.340 | 0.320 | False | 354 | 0.319 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.296 | 0.647 | 0.705 | False | 135 | 0.706 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.401 | n/a | 0.599 | True | 1 | 0.599 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.726 | 0.863 | 0.275 | False | 312 | 0.277 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.230 | n/a | 0.770 | True | 207 | 0.770 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.304 | n/a | 0.696 | True | 81 | 0.696 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.323 | n/a | 0.677 | True | 3 | 0.677 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.512 | n/a | 0.488 | True | 81 | 0.488 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.167 | n/a | 0.833 | True | 1 | 0.833 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.375 | n/a | 0.625 | True | 210 | 0.625 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.378 | n/a | 0.622 | True | 9 | 0.622 |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | 0.704 | n/a | 0.296 | True | 618 | 0.296 |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | 0.197 | n/a | 0.803 | True | 126 | 0.803 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.531 | n/a | 0.469 | True | 144 | 0.469 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.496 | n/a | 0.504 | True | 228 | 0.504 |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | 0.204 | 0.601 | 0.797 | False | 291 | 0.798 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | 0.259 | n/a | 0.741 | True | 327 | 0.741 |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | 0.468 | 0.734 | 0.533 | False | 318 | 0.533 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | 0.025 | n/a | 0.975 | True | 1 | 0.975 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.432 | n/a | 0.568 | True | 138 | 0.568 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.088 | n/a | 0.912 | True | 141 | 0.912 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.500 | 0.251 | 0.499 | False | 144 | 0.498 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.106 | n/a | 0.894 | True | 27 | 0.894 |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | 0.579 | n/a | 0.421 | True | 372 | 0.421 |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | 0.431 | 0.216 | 0.568 | False | 357 | 0.567 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | 0.664 | n/a | 0.336 | True | 423 | 0.336 |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | 0.221 | n/a | 0.779 | True | 162 | 0.779 |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | 0.104 | 0.052 | 0.895 | False | 1 | 0.893 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | 0.299 | 0.648 | 0.703 | False | 12 | 0.704 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | 0.224 | n/a | 0.776 | True | 213 | 0.776 |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | 0.130 | n/a | 0.870 | True | 12 | 0.870 |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | 0.619 | 0.809 | 0.382 | False | 360 | 0.383 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | 0.118 | n/a | 0.882 | True | 162 | 0.882 |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | 0.621 | n/a | 0.379 | True | 195 | 0.379 |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | 0.704 | n/a | 0.296 | True | 207 | 0.296 |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | 0.235 | n/a | 0.765 | True | 210 | 0.765 |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | 0.247 | n/a | 0.753 | True | 306 | 0.753 |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | 0.413 | 0.706 | 0.589 | False | 375 | 0.590 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | 0.025 | n/a | 0.975 | True | 1 | 0.975 |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | 0.481 | 0.740 | 0.520 | False | 147 | 0.521 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.975 | n/a | 0.025 | True | 2262 | 0.025 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.921 | n/a | 0.079 | True | 6555 | 0.079 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.846 | 0.530 | 0.067 | False | 6576 | 0.073 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.736 | 0.642 | 0.000 | False | 5091 | 0.105 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.580 | 0.600 | 0.000 | False | 5091 | 0.105 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.550 | 0.495 | 0.029 | False | 4281 | 0.024 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.954 | n/a | 0.046 | True | 5241 | 0.046 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.906 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.939 | n/a | 0.061 | True | 7215 | 0.061 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.951 | n/a | 0.049 | True | 7518 | 0.049 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.857 | n/a | 0.143 | True | 6774 | 0.143 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.737 | n/a | 0.263 | True | 5823 | 0.263 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 0.967 | n/a | 0.033 | True | 5823 | 0.033 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 0.956 | n/a | 0.044 | True | 5823 | 0.044 |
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
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.540 | 0.572 | 0.000 | False | 5538 | 0.078 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.638 | 0.589 | 0.000 | False | 5538 | 0.078 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.935 | 0.968 | 0.065 | False | 5613 | 0.065 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.942 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.457 | 0.505 | 0.002 | False | 3567 | 0.007 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.449 | n/a | 0.551 | True | 366 | 0.551 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.474 | 0.238 | 0.525 | False | 435 | 0.524 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.437 | 0.718 | 0.565 | False | 303 | 0.566 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.276 | 0.637 | 0.726 | False | 156 | 0.727 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.257 | n/a | 0.743 | True | 351 | 0.743 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.734 | 0.367 | 0.265 | False | 489 | 0.265 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.282 | 0.640 | 0.720 | False | 153 | 0.720 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.484 | n/a | 0.516 | True | 174 | 0.516 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.771 | 0.885 | 0.229 | False | 363 | 0.231 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.147 | n/a | 0.853 | True | 357 | 0.853 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.300 | n/a | 0.700 | True | 195 | 0.700 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.316 | n/a | 0.684 | True | 252 | 0.684 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.572 | n/a | 0.428 | True | 372 | 0.428 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.135 | n/a | 0.865 | True | 12 | 0.865 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.428 | n/a | 0.572 | True | 558 | 0.572 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.303 | n/a | 0.697 | True | 372 | 0.697 |
| turning_on_radio_sel4 / turning_on_radio_313_0 | radio_89 | 0.698 | n/a | 0.302 | True | 2253 | 0.302 |
| turning_on_radio_sel4 / turning_on_radio_314_0 | radio_89 | 0.161 | n/a | 0.839 | True | 348 | 0.839 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.488 | n/a | 0.512 | True | 951 | 0.512 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.520 | n/a | 0.480 | True | 558 | 0.480 |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | 0.199 | 0.599 | 0.803 | False | 318 | 0.803 |
| turning_on_radio_sel4 / turning_on_radio_318_0 | radio_89 | 0.294 | n/a | 0.706 | True | 717 | 0.706 |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | 0.421 | 0.710 | 0.580 | False | 657 | 0.581 |
| turning_on_radio_sel4 / turning_on_radio_320_0 | radio_89 | 0.004 | n/a | 0.996 | True | 12 | 0.996 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.493 | n/a | 0.507 | True | 1236 | 0.507 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.123 | n/a | 0.877 | True | 273 | 0.877 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.521 | 0.261 | 0.477 | False | 231 | 0.476 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.111 | n/a | 0.889 | True | 126 | 0.889 |
| turning_on_radio_sel5 / turning_on_radio_305_0 | radio_89 | 0.589 | n/a | 0.411 | True | 447 | 0.411 |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | 0.435 | 0.218 | 0.564 | False | 468 | 0.562 |
| turning_on_radio_sel5 / turning_on_radio_307_0 | radio_89 | 0.296 | n/a | 0.704 | True | 633 | 0.704 |
| turning_on_radio_sel5 / turning_on_radio_308_0 | radio_89 | 0.233 | n/a | 0.767 | True | 174 | 0.767 |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | 0.011 | 0.504 | 0.991 | False | 12 | 0.991 |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | 0.355 | 0.677 | 0.647 | False | 189 | 0.648 |
| turning_on_radio_sel6 / turning_on_radio_311_0 | radio_89 | 0.267 | n/a | 0.733 | True | 771 | 0.733 |
| turning_on_radio_sel6 / turning_on_radio_312_0 | radio_89 | 0.135 | n/a | 0.865 | True | 435 | 0.865 |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | 0.681 | 0.840 | 0.320 | False | 615 | 0.322 |
| turning_on_radio_sel6 / turning_on_radio_314_0 | radio_89 | 0.115 | n/a | 0.885 | True | 372 | 0.885 |
| turning_on_radio_sel6 / turning_on_radio_315_0 | radio_89 | 0.637 | n/a | 0.363 | True | 1347 | 0.363 |
| turning_on_radio_sel6 / turning_on_radio_316_0 | radio_89 | 0.738 | n/a | 0.262 | True | 510 | 0.262 |
| turning_on_radio_sel6 / turning_on_radio_317_0 | radio_89 | 0.217 | n/a | 0.783 | True | 471 | 0.783 |
| turning_on_radio_sel6 / turning_on_radio_318_0 | radio_89 | 0.238 | n/a | 0.762 | True | 393 | 0.762 |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | 0.436 | 0.718 | 0.565 | False | 603 | 0.566 |
| turning_on_radio_sel6 / turning_on_radio_320_0 | radio_89 | 0.008 | n/a | 0.992 | True | 27 | 0.992 |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | 0.519 | 0.759 | 0.482 | False | 651 | 0.483 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | on | 7836 | 23 | 0 | 8 / 24 | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | on | 5886 | 673 | 0 | 658 / 1974 | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | on | 7047 | 286 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 7806 | 33 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | on | 4989 | 972 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | on | 3759 | 1382 | 1 | 11 / 33 (ALREADY in new state before: not a detection) | 129 / 387 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | on | 4407 | 1166 | 0 | 1 / 3 | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | on | 7164 | 247 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 1 / 3 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 6387 | 506 | 0 | 7 / 21 | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | on | 2775 | 1077 | 0 | 69 / 207 | 915 / 2745 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | on | 3363 | 881 | 1 | 3 / 9 (ALREADY in new state before: not a detection) | 719 / 2157 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | on | 6002 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | on | 7443 | 154 | 0 | 13 / 39 | MISSED (never within the truth stretch) |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | on | 3573 | 1444 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | on | 5514 | 797 | 0 | 123 / 369 | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | on | 2796 | 1703 | 0 | 179 / 537 | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | on | 5526 | 793 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 0 | 0 / 0 | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | on | 1125 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel4 / turning_on_radio_317_0 | radio_89 | on | 1612 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel4 / turning_on_radio_319_0 | radio_89 | on | 1564 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | on | 1255 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel5 / turning_on_radio_306_0 | radio_89 | on | 1484 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel5 / turning_on_radio_309_0 | radio_89 | on | 1346 | 1 | 1 | MISSED (never within the truth stretch) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel5 / turning_on_radio_310_0 | radio_89 | on | 1060 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel6 / turning_on_radio_313_0 | radio_89 | on | 1115 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel6 / turning_on_radio_319_0 | radio_89 | on | 1384 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel9 / turning_on_radio_301_0 | radio_89 | on | 1256 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
