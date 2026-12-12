# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'spatial_so400m/gc_head.py:score_pooled'}`; thresholds (logit): {"inside": 0.689, "open": -4.95, "toggled_on": -6.521}; rows with feature 127883/296394 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 17028 | 7 | 17021 | 0.034 | 0.517 | 1.000 | 0.966 | 0.668 |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 109908 | 11066 | 98842 | 0.879 | 0.520 | 0.071 | 0.030 | 0.724 |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 752 | 0 | 752 | 1.000 | n/a | n/a | 0.000 | n/a |
| 25 | open | TRAINED task (OPEN training task 25, demos; new instance) | 195 | 0 | 195 | 0.892 | n/a | n/a | 0.108 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 376 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 195 (6536) | 0 | 0.892 | n/a | 0.108 | 21 | 7 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 415 (2635) | 23 | 0.945 | 0.500 | 0.000 | 0 | 0 | 0.808 | 0.020, 0.135, 0.166, 0.199, 0.207 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 2164 (2635) | 664 | 0.695 | 0.514 | 0.017 | 25 | 3 | 0.581 | 0.045, 0.487, 0.087, 0.061, 0.126 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 288 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 2269 (2635) | 0 | 0.999 | n/a | 0.001 | 3 | 1 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 2079 (2635) | 0 | 1.000 | n/a | 0.000 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 1109 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 2286 (2635) | 0 | 0.734 | n/a | 0.266 | 609 | 50 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 2250 (2635) | 286 | 0.823 | 0.636 | 0.113 | 222 | 12 | 0.752 | 0.381, 0.467, 0.728, 0.342, 0.592 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 2181 (2635) | 0 | 0.960 | n/a | 0.040 | 87 | 7 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 2326 (2635) | 0 | 0.842 | n/a | 0.158 | 367 | 34 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 2304 (2635) | 0 | 0.813 | n/a | 0.187 | 431 | 36 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1609 (2635) | 0 | 0.991 | n/a | 0.009 | 15 | 2 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 277 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 175 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 163 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 1719 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 1774 (2635) | 33 | 0.974 | 0.511 | 0.008 | 14 | 2 | 0.633 | 0.438, 0.007, 0.022, 0.110, 0.096 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 1724 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 112 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 338 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 331 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 1622 (2635) | 580 | 0.645 | 0.506 | 0.005 | 5 | 1 | 0.739 | 0.014, 0.038, 0.033, 0.027, 0.064 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 1608 (2635) | 958 | 0.413 | 0.507 | 0.000 | 0 | 0 | 0.780 | 0.000, 0.000, 0.020, 0.000, 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 658 (2635) | 0 | 0.988 | n/a | 0.012 | 8 | 2 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 29 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 50 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 23 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 2259 (2635) | 1166 | 0.479 | 0.494 | 0.023 | 25 | 4 | 0.912 | 0.002, 0.040, 0.037, 0.056, 0.047 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 2272 (2635) | 0 | 0.981 | n/a | 0.019 | 43 | 9 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 1696 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 1324 (2635) | 0 | 0.989 | n/a | 0.011 | 14 | 2 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 1273 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 24 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 1825 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 1845 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 56 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 2048 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2416 (2635) | 0 | 0.870 | n/a | 0.130 | 313 | 93 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 1717 (2635) | 0 | 0.903 | n/a | 0.097 | 167 | 16 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 153 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 155 (2635) | 0 | 0.987 | n/a | 0.013 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 1784 (2635) | 0 | 0.948 | n/a | 0.052 | 92 | 21 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 1670 (2635) | 0 | 0.996 | n/a | 0.004 | 6 | 1 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 1691 (2635) | 0 | 0.992 | n/a | 0.008 | 14 | 8 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | False | 170 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | False | 774 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | False | 186 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 160 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 71 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 2225 (2635) | 0 | 0.970 | n/a | 0.030 | 67 | 6 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 791 (2635) | 0 | 0.995 | n/a | 0.005 | 4 | 2 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 1748 (2635) | 0 | 0.999 | n/a | 0.001 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 195 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 2015 (2635) | 0 | 1.000 | n/a | 0.000 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 2134 (2635) | 506 | 0.762 | 0.501 | 0.003 | 5 | 1 | 0.778 | 0.031, 0.009, 0.052, 0.030, 0.051 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 2022 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 1939 (2635) | 0 | 0.997 | n/a | 0.003 | 6 | 2 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 1849 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 2168 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | True | 1685 (2002) | 1077 | 0.466 | 0.578 | 0.018 | 11 | 7 | 0.944 | 0.002, 0.018, 0.028, 0.033, 0.023 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | True | 1671 (2002) | 881 | 0.563 | 0.584 | 0.024 | 19 | 4 | 0.828 | 0.303, 0.495, 0.704, 0.554, 0.708 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | True | 1471 (2002) | 1 | 0.956 | 0.978 | 0.044 | 64 | 19 | 0.995 | 0.005 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 198 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 1070 (2635) | 0 | 0.994 | n/a | 0.006 | 6 | 1 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 1369 (2635) | 154 | 0.882 | 0.500 | 0.007 | 8 | 3 | 0.416 | 0.007, 0.093, 0.040, 0.665, 0.528 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 364 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 2307 (2635) | 0 | 0.999 | n/a | 0.001 | 2 | 2 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 2053 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | False | 1929 (2635) | 0 | 0.991 | n/a | 0.009 | 17 | 2 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | False | 89 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | False | 131 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | False | 2068 (2635) | 1444 | 0.351 | 0.531 | 0.014 | 9 | 6 | 0.541 | 0.008, 0.008, 0.050, 0.018, 0.127 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | False | 1545 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | False | 1643 (2635) | 0 | 0.978 | n/a | 0.022 | 36 | 6 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | False | 862 (2635) | 0 | 0.998 | n/a | 0.002 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | False | 1097 (2635) | 0 | 0.996 | n/a | 0.004 | 4 | 2 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | False | 324 (2635) | 0 | 0.994 | n/a | 0.006 | 2 | 1 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 234 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 25 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 2211 (2635) | 797 | 0.620 | 0.486 | 0.033 | 47 | 26 | 0.651 | 0.022, 0.105, 0.049, 0.053, 0.052 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 43 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 2250 (2635) | 1703 | 0.266 | 0.515 | 0.000 | 0 | 0 | 0.801 | 0.033, 0.002, 0.161, 0.110, 0.159 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 57 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 2062 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2414 (2635) | 793 | 0.630 | 0.494 | 0.107 | 174 | 15 | 0.495 | 0.153, 0.036, 0.212, 0.110, 0.168 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | False | 1373 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | False | 1395 (2635) | 0 | 0.986 | n/a | 0.014 | 19 | 4 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | False | 1430 (2635) | 0 | 0.998 | n/a | 0.002 | 3 | 2 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 958 (1076) | 0 | 0.001 | n/a | 0.999 | 957 | 924 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 385 (483) | 1 | 0.200 | 0.599 | 0.802 | 308 | 245 | 0.979 | 0.021 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 339 (387) | 1 | 0.059 | 0.528 | 0.944 | 319 | 252 | 0.754 | 0.246 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 379 (392) | 1 | 0.021 | 0.509 | 0.981 | 371 | 262 | 0.817 | 0.183 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | False | 963 (1076) | 0 | 0.004 | n/a | 0.996 | 959 | 926 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 431 (548) | 1 | 0.044 | 0.521 | 0.958 | 412 | 363 | 0.947 | 0.053 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 580 (625) | 1 | 0.024 | 0.511 | 0.978 | 566 | 522 | 0.444 | 0.556 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 1067 (1076) | 0 | 0.012 | n/a | 0.988 | 1054 | 755 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | True | 330 (376) | 1 | 0.061 | 0.529 | 0.942 | 310 | 109 | 0.647 | 0.353 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | False | 433 (1076) | 0 | 0.016 | n/a | 0.984 | 426 | 168 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | False | 1076 (1076) | 0 | 0.059 | n/a | 0.941 | 1012 | 1010 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | False | 848 (1076) | 0 | 0.000 | n/a | 1.000 | 848 | 848 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | False | 1076 (1076) | 0 | 0.032 | n/a | 0.968 | 1042 | 372 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | False | 1076 (1076) | 0 | 0.059 | n/a | 0.941 | 1012 | 558 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | False | 1000 (1076) | 0 | 0.027 | n/a | 0.973 | 973 | 960 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | False | 1076 (1076) | 0 | 0.020 | n/a | 0.980 | 1054 | 980 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | False | 1041 (1076) | 0 | 0.043 | n/a | 0.957 | 996 | 613 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | False | 985 (1076) | 0 | 0.028 | n/a | 0.972 | 957 | 611 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | False | 1031 (1076) | 0 | 0.018 | n/a | 0.982 | 1012 | 428 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | False | 461 (1076) | 0 | 0.046 | n/a | 0.954 | 440 | 298 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | True | 417 (420) | 1 | 0.189 | 0.594 | 0.812 | 338 | 329 | 0.815 | 0.185 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | False | 1076 (1076) | 0 | 0.000 | n/a | 1.000 | 1076 | 1076 | n/a | n/a |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.997 | n/a | 0.003 | True | 2259 | 0.003 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.764 | 0.537 | 0.000 | False | 6309 | 0.019 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.781 | n/a | 0.219 | True | 1464 | 0.219 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.863 | 0.581 | 0.058 | False | 2655 | 0.076 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 0.990 | n/a | 0.010 | True | 2670 | 0.010 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.822 | n/a | 0.178 | True | 2880 | 0.178 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.798 | n/a | 0.202 | True | 2910 | 0.202 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.631 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.476 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.994 | n/a | 0.006 | True | 4251 | 0.006 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.872 | n/a | 0.128 | True | 6285 | 0.128 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.951 | n/a | 0.049 | True | 5838 | 0.049 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.981 | n/a | 0.019 | True | 4710 | 0.019 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 0.986 | n/a | 0.014 | True | 4023 | 0.014 |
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
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.554 | 0.586 | 0.004 | False | 2763 | 0.096 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.640 | 0.592 | 0.007 | False | 2763 | 0.088 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.985 | 0.993 | 0.015 | False | 5913 | 0.015 |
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
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.481 | 0.527 | 0.000 | False | 3573 | 0.029 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.986 | n/a | 0.014 | True | 6735 | 0.014 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.688 | 0.493 | 0.013 | False | 4524 | 0.009 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.363 | 0.507 | 0.000 | False | 4524 | 0.009 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.700 | 0.529 | 0.042 | False | 3285 | 0.060 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.112 | n/a | 0.888 | True | 360 | 0.888 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.393 | 0.696 | 0.608 | False | 309 | 0.609 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.168 | 0.583 | 0.834 | False | 162 | 0.835 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.015 | 0.506 | 0.987 | False | 15 | 0.987 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.107 | n/a | 0.893 | True | 345 | 0.893 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.250 | 0.624 | 0.751 | False | 360 | 0.752 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.098 | 0.548 | 0.904 | False | 150 | 0.904 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.007 | n/a | 0.993 | True | 21 | 0.993 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.152 | 0.575 | 0.851 | False | 144 | 0.851 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.058 | n/a | 0.942 | True | 186 | 0.942 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.067 | n/a | 0.933 | True | 216 | 0.933 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.002 | n/a | 0.998 | True | 6 | 0.998 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.017 | n/a | 0.983 | True | 6 | 0.983 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.053 | n/a | 0.947 | True | 6 | 0.947 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.110 | n/a | 0.890 | True | 354 | 0.890 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.004 | n/a | 0.996 | True | 12 | 0.996 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.081 | n/a | 0.919 | True | 117 | 0.919 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.068 | n/a | 0.932 | True | 210 | 0.932 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.045 | n/a | 0.955 | True | 144 | 0.955 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.046 | n/a | 0.954 | True | 132 | 0.954 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.221 | 0.610 | 0.780 | False | 276 | 0.781 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.002 | n/a | 0.998 | True | 6 | 0.998 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.997 | n/a | 0.003 | True | 2232 | 0.003 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.746 | 0.515 | 0.013 | False | 3234 | 0.020 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 0.999 | n/a | 0.001 | True | 7359 | 0.001 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | True | 3180 | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | True | 7779 | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.769 | n/a | 0.231 | True | 1455 | 0.231 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.849 | 0.645 | 0.095 | False | 1488 | 0.126 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 0.967 | n/a | 0.033 | True | 2517 | 0.033 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.861 | n/a | 0.139 | True | 1404 | 0.139 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.836 | n/a | 0.164 | True | 1395 | 0.164 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.994 | n/a | 0.006 | True | 3249 | 0.006 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.983 | 0.512 | 0.005 | False | 4161 | 0.006 |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.633 | 0.504 | 0.003 | False | 3915 | 0.006 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.481 | 0.505 | 0.000 | False | 3762 | 0.005 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.997 | n/a | 0.003 | True | 3768 | 0.003 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.553 | 0.497 | 0.017 | False | 4248 | 0.014 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.984 | n/a | 0.016 | True | 4245 | 0.016 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 4335 | 0.001 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 0.995 | n/a | 0.005 | True | 4437 | 0.005 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.881 | n/a | 0.119 | True | 6228 | 0.119 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.937 | n/a | 0.063 | True | 3459 | 0.063 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 2862 | 0.001 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.965 | n/a | 0.035 | True | 2631 | 0.035 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | 0.791 | n/a | 0.209 | True | 2925 | 0.209 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | 0.995 | n/a | 0.005 | True | 2871 | 0.005 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 0.975 | n/a | 0.025 | True | 3861 | 0.025 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | 0.998 | n/a | 0.002 | True | 3765 | 0.002 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | True | 6369 | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | True | 7728 | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | 0.807 | 0.502 | 0.002 | False | 3873 | 0.003 |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 7773 | 0.001 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.998 | n/a | 0.002 | True | 3240 | 0.002 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.550 | 0.581 | 0.012 | False | 2739 | 0.099 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.635 | 0.588 | 0.017 | False | 2739 | 0.094 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.968 | 0.984 | 0.032 | False | 4044 | 0.032 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 4782 | 0.002 |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 0.939 | 0.502 | 0.003 | False | 4869 | 0.003 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.999 | n/a | 0.001 | True | 2418 | 0.001 |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 0.994 | n/a | 0.006 | True | 4293 | 0.006 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.491 | 0.535 | 0.008 | False | 3543 | 0.046 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.986 | n/a | 0.014 | True | 6633 | 0.014 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 0.999 | n/a | 0.001 | True | 5259 | 0.001 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 0.998 | n/a | 0.002 | True | 6291 | 0.002 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 5259 | 0.001 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.681 | 0.490 | 0.026 | False | 3039 | 0.019 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.373 | 0.515 | 0.000 | False | 2886 | 0.020 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.661 | 0.500 | 0.094 | False | 3132 | 0.094 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 0.993 | n/a | 0.007 | True | 6501 | 0.007 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 0.999 | n/a | 0.001 | True | 7353 | 0.001 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.111 | n/a | 0.889 | True | 354 | 0.889 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.362 | 0.680 | 0.639 | False | 303 | 0.640 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.176 | 0.587 | 0.826 | False | 147 | 0.827 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.020 | 0.509 | 0.982 | False | 3 | 0.982 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.109 | n/a | 0.891 | True | 339 | 0.891 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.248 | 0.623 | 0.753 | False | 354 | 0.754 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.094 | 0.546 | 0.907 | False | 144 | 0.907 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.012 | n/a | 0.988 | True | 3 | 0.988 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.176 | 0.587 | 0.827 | False | 138 | 0.827 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.061 | n/a | 0.939 | True | 177 | 0.939 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.059 | n/a | 0.941 | True | 183 | 0.941 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.000 | n/a | 1.000 | True | 1 | 1.000 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.032 | n/a | 0.968 | True | 1 | 0.968 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.059 | n/a | 0.941 | True | 1 | 0.941 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.096 | n/a | 0.904 | True | 210 | 0.904 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.020 | n/a | 0.980 | True | 3 | 0.980 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.074 | n/a | 0.926 | True | 111 | 0.926 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.089 | n/a | 0.911 | True | 204 | 0.911 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.059 | n/a | 0.941 | True | 135 | 0.941 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.059 | n/a | 0.941 | True | 126 | 0.941 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.195 | 0.597 | 0.807 | False | 201 | 0.807 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.000 | n/a | 1.000 | True | 1 | 1.000 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 0.998 | n/a | 0.002 | True | 2343 | 0.002 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | 0.801 | n/a | 0.199 | True | 2793 | 0.199 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | 0.912 | 0.594 | 0.000 | False | 7407 | 0.020 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | 0.997 | n/a | 0.003 | True | 7407 | 0.003 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.842 | n/a | 0.158 | True | 2907 | 0.158 |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.781 | n/a | 0.219 | True | 2916 | 0.219 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.631 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.476 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 0.973 | n/a | 0.027 | True | 4257 | 0.027 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.848 | n/a | 0.152 | True | 6303 | 0.152 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.939 | n/a | 0.061 | True | 5844 | 0.061 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | 0.980 | n/a | 0.020 | True | 5829 | 0.020 |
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
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.500 | 0.535 | 0.000 | False | 3996 | 0.038 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.598 | 0.543 | 0.000 | False | 3996 | 0.038 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | 0.986 | 0.993 | 0.014 | False | 5919 | 0.014 |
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
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.454 | 0.502 | 0.000 | False | 6837 | 0.002 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | 0.998 | n/a | 0.002 | True | 6837 | 0.002 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 0.688 | 0.493 | 0.013 | False | 4530 | 0.009 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 0.363 | 0.507 | 0.000 | False | 4530 | 0.009 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.707 | 0.535 | 0.031 | False | 3405 | 0.052 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 0.113 | n/a | 0.887 | True | 366 | 0.887 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.472 | 0.735 | 0.529 | False | 681 | 0.530 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.147 | 0.573 | 0.855 | False | 168 | 0.855 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.020 | 0.509 | 0.982 | False | 21 | 0.982 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 0.109 | n/a | 0.891 | True | 351 | 0.891 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.245 | 0.622 | 0.757 | False | 399 | 0.757 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.085 | 0.542 | 0.917 | False | 156 | 0.917 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 0.008 | n/a | 0.992 | True | 27 | 0.992 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.136 | 0.567 | 0.867 | False | 150 | 0.867 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 0.059 | n/a | 0.941 | True | 192 | 0.941 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 0.069 | n/a | 0.931 | True | 222 | 0.931 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 0.004 | n/a | 0.996 | True | 12 | 0.996 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 0.004 | n/a | 0.996 | True | 12 | 0.996 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 0.099 | n/a | 0.901 | True | 183 | 0.901 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 0.112 | n/a | 0.888 | True | 360 | 0.888 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 0.016 | n/a | 0.984 | True | 51 | 0.984 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 0.058 | n/a | 0.942 | True | 123 | 0.942 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 0.067 | n/a | 0.933 | True | 216 | 0.933 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 0.046 | n/a | 0.954 | True | 150 | 0.954 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 0.043 | n/a | 0.957 | True | 138 | 0.957 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.226 | 0.612 | 0.776 | False | 282 | 0.776 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 0.004 | n/a | 0.996 | True | 12 | 0.996 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | on | 7836 | 23 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | on | 5886 | 673 | 0 | 85 / 255 | 141 / 423 |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | on | 7047 | 286 | 0 | 12 / 36 | 26 / 78 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 7806 | 33 | 0 | 1 / 3 | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | on | 4989 | 972 | 0 | 511 / 1533 | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | on | 3759 | 1382 | 0 | 1 / 3 | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | on | 4407 | 1166 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 6387 | 506 | 0 | 462 / 1386 | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | on | 2775 | 1077 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | on | 3363 | 881 | 0 | 168 / 504 | 201 / 603 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | on | 6002 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | on | 7443 | 154 | 0 | 0 / 0 | MISSED (never within the truth stretch) |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | on | 3573 | 1444 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | on | 5514 | 797 | 0 | 0 / 0 | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | on | 2796 | 1703 | 0 | 30 / 90 | 576 / 1728 |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | on | 5526 | 793 | 0 | 1 / 3 | 22 / 66 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | on | 1125 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | on | 1255 | 1 | 1 | 0 / 0 (ALREADY in new state before: not a detection) | 0 / 0 (ALREADY in new state before: not a detection) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
