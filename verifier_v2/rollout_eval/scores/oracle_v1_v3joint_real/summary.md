# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt', 'config_id': 'A_mlp256_do0.5_wd0.01_ep20', 'train_rows': 'pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1', 'n_train_rows': 88631}`; thresholds (logit): {"inside": -0.43, "open": -5.617, "toggled_on": -11.835}; rows with feature 11325/32100 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 4139 | 5 | 4134 | 0.014 | 0.507 | 1.000 | 0.987 | 0.565 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 6239 | 0 | 6239 | 0.918 | n/a | n/a | 0.082 | n/a |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 752 | 0 | 752 | 1.000 | n/a | n/a | 0.000 | n/a |
| 25 | open | TRAINED task (OPEN training task 25, demos; new instance) | 195 | 0 | 195 | 0.774 | n/a | n/a | 0.226 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 195 (6536) | 0 | 0.774 | n/a | 0.226 | 44 | 12 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 2326 (2635) | 0 | 0.903 | n/a | 0.097 | 226 | 17 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 2304 (2635) | 0 | 0.889 | n/a | 0.111 | 255 | 12 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1609 (2635) | 0 | 0.979 | n/a | 0.021 | 33 | 4 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 958 (1076) | 0 | 0.000 | n/a | 1.000 | 958 | 958 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 385 (483) | 1 | 0.023 | 0.510 | 0.979 | 376 | 277 | 0.513 | 0.487 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 339 (387) | 1 | 0.003 | 0.500 | 1.000 | 338 | 277 | 0.787 | 0.213 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 379 (392) | 1 | 0.005 | 0.501 | 0.997 | 377 | 265 | 0.960 | 0.040 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 431 (548) | 1 | 0.097 | 0.548 | 0.905 | 389 | 318 | 0.191 | 0.809 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 580 (625) | 1 | 0.003 | 0.501 | 0.998 | 578 | 546 | 0.539 | 0.461 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 1067 (1076) | 0 | 0.003 | n/a | 0.997 | 1064 | 1001 | n/a | n/a |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.973 | n/a | 0.027 | True | 2256 | 0.027 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.959 | n/a | 0.041 | True | 4362 | 0.041 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.915 | n/a | 0.085 | True | 2682 | 0.085 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.112 | n/a | 0.888 | True | 360 | 0.888 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.211 | 0.605 | 0.790 | False | 303 | 0.791 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.127 | 0.562 | 0.876 | False | 144 | 0.876 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.008 | 0.503 | 0.995 | False | 6 | 0.995 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.263 | 0.631 | 0.739 | False | 357 | 0.739 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.077 | 0.538 | 0.925 | False | 141 | 0.925 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.002 | n/a | 0.998 | True | 6 | 0.998 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.972 | n/a | 0.028 | True | 2202 | 0.028 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.914 | n/a | 0.086 | True | 1362 | 0.086 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.903 | n/a | 0.097 | True | 2628 | 0.097 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.987 | n/a | 0.013 | True | 2742 | 0.013 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.110 | n/a | 0.890 | True | 354 | 0.890 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.222 | 0.610 | 0.780 | False | 297 | 0.781 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.121 | 0.560 | 0.881 | False | 138 | 0.881 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.005 | 0.501 | 0.997 | False | 1 | 0.997 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.290 | 0.644 | 0.711 | False | 351 | 0.712 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.075 | 0.537 | 0.926 | False | 135 | 0.926 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.003 | n/a | 0.997 | True | 1 | 0.997 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.974 | n/a | 0.026 | True | 2262 | 0.026 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.936 | n/a | 0.064 | True | 4368 | 0.064 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.962 | n/a | 0.038 | True | 7104 | 0.038 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.113 | n/a | 0.887 | True | 366 | 0.887 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.251 | 0.624 | 0.751 | False | 360 | 0.752 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.132 | 0.565 | 0.870 | False | 150 | 0.871 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.013 | 0.505 | 0.990 | False | 12 | 0.990 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.223 | 0.611 | 0.779 | False | 363 | 0.779 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.080 | 0.539 | 0.921 | False | 147 | 0.922 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.004 | n/a | 0.996 | True | 12 | 0.996 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
