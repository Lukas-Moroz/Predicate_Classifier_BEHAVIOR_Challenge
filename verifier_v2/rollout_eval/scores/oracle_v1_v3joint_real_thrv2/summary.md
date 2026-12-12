# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt', 'config_id': 'A_mlp256_do0.5_wd0.01_ep20', 'train_rows': 'pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1', 'n_train_rows': 88631, 'threshold_rule_v2': {'inside': {'threshold_logit': -0.06001526117324829, 'old_threshold_logit': -0.4298761487007141, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.17966993177573656, 'n_pool': 26237, 'folds': [50, 54, 62, 67, 70, 91], 'macro_ba_new': 0.6874102254490895, 'macro_ba_at_old': 0.6866681613498947, 'pred_pos_rate_new': 0.27930022487327055, 'pred_pos_rate_old': 0.29382170217631587, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'open': {'threshold_logit': -4.387665271759033, 'old_threshold_logit': -5.616735458374023, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.3466774280333602, 'n_pool': 55755, 'folds': [2, 8, 25, 67, 70], 'macro_ba_new': 0.715377583717311, 'macro_ba_at_old': 0.7132906387829889, 'pred_pos_rate_new': 0.420159626939288, 'pred_pos_rate_old': 0.48469195587839653, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}, 'toggled_on': {'threshold_logit': -6.225625514984131, 'old_threshold_logit': -11.834922790527344, 'how': 'constrained argmax macro-BA', 'pool_prior': 0.137219460762163, 'n_pool': 6639, 'folds': [0, 70, 77], 'macro_ba_new': 0.6019432492335798, 'macro_ba_at_old': 0.6609861948939034, 'pred_pos_rate_new': 0.23331827082391932, 'pred_pos_rate_old': 0.6288597680373551, 'config_id': 'A_mlp256_do0.5_wd0.01_ep20'}}}`; thresholds (logit): {"inside": -0.06, "open": -4.388, "toggled_on": -6.226}; rows with feature 11325/32100 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 4139 | 5 | 4134 | 0.368 | 0.584 | 0.800 | 0.632 | 0.565 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 6239 | 0 | 6239 | 0.968 | n/a | n/a | 0.032 | n/a |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 752 | 0 | 752 | 1.000 | n/a | n/a | 0.000 | n/a |
| 25 | open | TRAINED task (OPEN training task 25, demos; new instance) | 195 | 0 | 195 | 0.841 | n/a | n/a | 0.159 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 195 (6536) | 0 | 0.841 | n/a | 0.159 | 31 | 10 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 2326 (2635) | 0 | 0.966 | n/a | 0.034 | 78 | 8 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 2304 (2635) | 0 | 0.950 | n/a | 0.050 | 115 | 5 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1609 (2635) | 0 | 0.996 | n/a | 0.004 | 7 | 1 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 958 (1076) | 0 | 0.332 | n/a | 0.668 | 640 | 310 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 385 (483) | 1 | 0.423 | 0.711 | 0.578 | 222 | 74 | 0.513 | 0.487 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 339 (387) | 1 | 0.327 | 0.663 | 0.675 | 228 | 139 | 0.787 | 0.213 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 379 (392) | 1 | 0.277 | 0.638 | 0.725 | 274 | 100 | 0.960 | 0.040 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 431 (548) | 1 | 0.592 | 0.297 | 0.407 | 175 | 89 | 0.191 | 0.809 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 580 (625) | 1 | 0.241 | 0.620 | 0.760 | 440 | 277 | 0.539 | 0.461 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 1067 (1076) | 0 | 0.405 | n/a | 0.595 | 635 | 218 | n/a | n/a |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.975 | n/a | 0.025 | True | 2256 | 0.025 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.980 | n/a | 0.020 | True | 4362 | 0.020 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.980 | n/a | 0.020 | True | 7062 | 0.020 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.498 | n/a | 0.502 | True | 360 | 0.502 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.623 | 0.312 | 0.376 | False | 429 | 0.375 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.411 | 0.705 | 0.591 | False | 156 | 0.592 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.265 | 0.632 | 0.737 | False | 150 | 0.737 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.684 | 0.343 | 0.314 | False | 441 | 0.314 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.304 | 0.651 | 0.697 | False | 147 | 0.698 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.420 | n/a | 0.580 | True | 168 | 0.580 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.995 | n/a | 0.005 | True | 2202 | 0.005 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.970 | n/a | 0.030 | True | 2607 | 0.030 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.956 | n/a | 0.044 | True | 2676 | 0.044 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.997 | n/a | 0.003 | True | 2742 | 0.003 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.405 | n/a | 0.595 | True | 354 | 0.595 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.540 | 0.770 | 0.461 | False | 300 | 0.462 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.411 | 0.705 | 0.591 | False | 150 | 0.592 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.268 | 0.633 | 0.734 | False | 21 | 0.735 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.679 | 0.340 | 0.320 | False | 354 | 0.319 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.296 | 0.647 | 0.705 | False | 135 | 0.706 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.401 | n/a | 0.599 | True | 1 | 0.599 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.975 | n/a | 0.025 | True | 2262 | 0.025 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.449 | n/a | 0.551 | True | 366 | 0.551 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.474 | 0.238 | 0.525 | False | 435 | 0.524 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.437 | 0.718 | 0.565 | False | 303 | 0.566 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.276 | 0.637 | 0.726 | False | 156 | 0.727 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.734 | 0.367 | 0.265 | False | 489 | 0.265 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.282 | 0.640 | 0.720 | False | 153 | 0.720 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.484 | n/a | 0.516 | True | 174 | 0.516 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 0 | 0 / 0 | 0 / 0 (ALREADY in new state before: not a detection) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
