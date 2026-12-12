# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt', 'config_id': 'A_mlp256_do0.5_wd0.01_ep20', 'train_rows': 'pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1', 'n_train_rows': 88631, 'threshold_rule_v2': {'inside': {'threshold_logit': -0.06001526117324829, 'old_threshold_logit': -0.4298761487007141, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.17966993177573656, 'n_pool': 26237, 'folds': [50, 54, 62, 67, 70, 91], 'macro_ba_new': 0.6874102254490895, 'macro_ba_at_old': 0.6866681613498947, 'pred_pos_rate_new': 0.27930022487327055, 'pred_pos_rate_old': 0.29382170217631587, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'open': {'threshold_logit': -4.387665271759033, 'old_threshold_logit': -5.616735458374023, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.3466774280333602, 'n_pool': 55755, 'folds': [2, 8, 25, 67, 70], 'macro_ba_new': 0.715377583717311, 'macro_ba_at_old': 0.7132906387829889, 'pred_pos_rate_new': 0.420159626939288, 'pred_pos_rate_old': 0.48469195587839653, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'toggled_on': {'threshold_logit': -6.225625514984131, 'old_threshold_logit': -11.834922790527344, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.137219460762163, 'n_pool': 6639, 'folds': [0, 70, 77], 'macro_ba_new': 0.6019432492335798, 'macro_ba_at_old': 0.6609861948939034, 'pred_pos_rate_new': 0.23331827082391932, 'pred_pos_rate_old': 0.6288597680373551, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}}}`; thresholds (logit): {"inside": -0.06, "open": -4.388, "toggled_on": -6.226}; rows with feature 11325/32100 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 4139 | 5 | 4134 | 0.863 | 0.632 | 0.400 | 0.136 | 0.760 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 6239 | 0 | 6239 | 0.981 | n/a | n/a | 0.019 | n/a |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 752 | 0 | 752 | 0.997 | n/a | n/a | 0.003 | n/a |
| 25 | open | TRAINED task (OPEN training task 25, demos; new instance) | 195 | 0 | 195 | 0.821 | n/a | n/a | 0.179 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 376 (6536) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 376 (6536) | 0 | 0.997 | n/a | 0.003 | 1 | 1 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 195 (6536) | 0 | 0.821 | n/a | 0.179 | 35 | 6 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 2326 (2635) | 0 | 0.981 | n/a | 0.019 | 44 | 3 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 2304 (2635) | 0 | 0.981 | n/a | 0.019 | 44 | 3 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1609 (2635) | 0 | 0.981 | n/a | 0.019 | 31 | 3 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 958 (1076) | 0 | 0.660 | n/a | 0.340 | 326 | 91 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 385 (483) | 1 | 0.945 | 0.474 | 0.052 | 20 | 3 | 0.940 | 0.060 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 339 (387) | 1 | 0.799 | 0.899 | 0.201 | 68 | 7 | 0.956 | 0.044 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 379 (392) | 1 | 0.807 | 0.903 | 0.193 | 73 | 13 | 0.873 | 0.127 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 431 (548) | 1 | 0.998 | 0.500 | 0.000 | 0 | 0 | 0.649 | 0.351 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 580 (625) | 1 | 0.893 | 0.447 | 0.105 | 61 | 5 | 0.613 | 0.387 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 1067 (1076) | 0 | 0.987 | n/a | 0.013 | 14 | 1 | n/a | n/a |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.976 | n/a | 0.024 | True | 2346 | 0.024 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.710 | n/a | 0.290 | True | 384 | 0.290 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.897 | 0.948 | 0.104 | False | 924 | 0.106 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.837 | 0.918 | 0.164 | False | 969 | 0.166 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.984 | 0.493 | 0.014 | False | 147 | 0.014 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | True | 2379 | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | True | 2379 | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.995 | n/a | 0.005 | True | 1 | 0.005 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.983 | n/a | 0.017 | True | 1962 | 0.017 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.983 | n/a | 0.017 | True | 1962 | 0.017 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.988 | n/a | 0.012 | True | 1962 | 0.012 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.697 | n/a | 0.303 | True | 354 | 0.303 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.957 | 0.479 | 0.041 | False | 294 | 0.041 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.824 | 0.912 | 0.176 | False | 138 | 0.178 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.814 | 0.907 | 0.187 | False | 276 | 0.189 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.901 | 0.451 | 0.098 | False | 135 | 0.098 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.987 | n/a | 0.013 | True | 261 | 0.013 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.976 | n/a | 0.024 | True | 2352 | 0.024 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.710 | n/a | 0.290 | True | 390 | 0.290 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.920 | 0.960 | 0.080 | False | 930 | 0.083 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.832 | 0.916 | 0.169 | False | 975 | 0.171 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.990 | 0.496 | 0.008 | False | 621 | 0.008 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
