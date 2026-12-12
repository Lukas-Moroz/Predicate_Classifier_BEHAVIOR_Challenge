# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt', 'config_id': 'A_mlp256_do0.5_wd0.01_ep20', 'train_rows': 'pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1', 'n_train_rows': 88631}`; thresholds (logit): {"inside": -0.43, "open": -5.617, "toggled_on": -11.835}; rows with feature 96/32100 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 48 | 1 | 47 | 0.021 | 0.500 | 1.000 | 1.000 | 0.851 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 48 | 0 | 48 | 1.000 | n/a | n/a | 0.000 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 0 (6536) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 0 (6536) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 0 (6536) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 24 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 24 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 24 (1076) | 0 | 0.000 | n/a | 1.000 | 24 | 24 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 24 (483) | 1 | 0.042 | 0.500 | 1.000 | 23 | 23 | 0.783 | 0.217 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 0 (387) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 0 (392) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 0 (548) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 0 (625) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.980 | n/a | 0.020 | True | 3162 | 0.020 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.957 | 0.978 | 0.044 | False | 1383 | 0.046 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.978 | n/a | 0.022 | True | 3156 | 0.022 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.952 | 0.976 | 0.048 | False | 1377 | 0.050 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.981 | n/a | 0.019 | True | 3168 | 0.019 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.961 | 0.980 | 0.039 | False | 1389 | 0.041 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
