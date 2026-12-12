# Rollout scoring (EXPLORATORY)

**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate passes the 'visually verified' rule. v3_joint selection.json verdicts: inside=not verified, open=not verified, toggled_on=not verified.

head: `{'head': 'spatial_so400m/gc_head.py:score_pooled'}`; thresholds (logit): {"inside": 0.689, "open": -4.95, "toggled_on": -6.521}; rows with feature 24/296394 (others = not_visible, not extracted); latches k:delta = 3:0.5, 1:0.0, 5:0.5 (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).

Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.

## Pooled per (task, predicate)

| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | toggled_on | TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints) | 2 | 0 | 2 | 0.000 | n/a | n/a | 1.000 | n/a |
| 1 | inside | NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen) | 21 | 0 | 21 | 0.952 | n/a | n/a | 0.048 | n/a |
| 25 | inside | task 25 not in INSIDE data (tupperware+fridge appears only in task 67) | 1 | 0 | 1 | 1.000 | n/a | n/a | 0.000 | n/a |

## Per episode and atom (per-frame verifier)

| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | False | 0 (6536) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | False | 1 (6536) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | False | 0 (6536) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel1 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 1 (543) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 0 (543) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 0 (543) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 0 (1575) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel2 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 2 (2635) | 0 | 0.500 | n/a | 0.500 | 1 | 1 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_302_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_303_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_304_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel5 / picking_up_trash_305_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_113,trash_can_116 | False | 2 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_307_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_113,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_308_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | True | 0 (2002) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | True | 0 (2002) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | True | 0 (2002) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_114,trash_can_116 | False | 2 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_114,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| picking_up_trash_sel7 / picking_up_trash_315_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_319_0 | can_of_soda_115,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_113,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_114,trash_can_116 | False | 0 (2635) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| picking_up_trash_sel8 / picking_up_trash_320_0 | can_of_soda_115,trash_can_116 | False | 1 (2635) | 0 | 1.000 | n/a | 0.000 | 0 | 0 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | True | 0 (483) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | True | 0 (387) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | True | 0 (392) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | True | 1 (548) | 0 | 0.000 | n/a | 1.000 | 1 | 1 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | True | 1 (625) | 0 | 0.000 | n/a | 1.000 | 1 | 1 | n/a | n/a |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | True | 0 (376) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | True | 0 (420) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | False | 0 (1076) | 0 | n/a | n/a | n/a | 0 | 0 | n/a | n/a |

## Latch k=3 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.631 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.476 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.462 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.560 | 0.500 | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.452 | 0.500 | 0.000 | False | None | 0.000 |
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
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Latch k=1 delta=0.0 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.631 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.476 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 0.867 | n/a | 0.133 | True | 6852 | 0.133 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.462 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.560 | 0.500 | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.452 | 0.500 | 0.000 | False | None | 0.000 |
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
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.788 | 0.894 | 0.212 | False | 1293 | 0.214 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.078 | 0.538 | 0.923 | False | 144 | 0.923 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Latch k=5 delta=0.5 (all labelled frames incl. not_visible)

| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |
|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_73,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | tupperware_74,fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| clearing_food_from_table_into_fridge_pilot / clearing_food_from_table_into_fridge_301_0 | fridge_petcxr_0 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 0.991 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 0.745 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel1 / picking_up_trash_304_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | 0.631 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | 0.476 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_311_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | 0.557 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_316_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel4 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel5 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | 0.462 | 0.500 | 0.000 | False | None | 0.000 |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | 0.560 | 0.500 | 0.000 | False | None | 0.000 |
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
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_113,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_114,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_313_0 | can_of_soda_115,trash_can_116 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | 0.452 | 0.500 | 0.000 | False | None | 0.000 |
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
| turning_on_radio_sel1 / turning_on_radio_305_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_305_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel2 / turning_on_radio_310_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | 0.997 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_302_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_303_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_304_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_307_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel3 / turning_on_radio_309_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_311_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_312_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_315_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel4 / turning_on_radio_316_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_301_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_302_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | 0.998 | 0.500 | 0.000 | False | None | 0.000 |
| turning_on_radio_sel5 / turning_on_radio_304_0 | radio_89 | 1.000 | n/a | 0.000 | False | None | 0.000 |

## Truth transitions and detection delay (logged frames = 3 env steps)

| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch 3:0.5 delay (frames / steps) |
|---|---|---|---|---|---|---|---|
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_113,trash_can_116 | on | 7836 | 23 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_301_0 | can_of_soda_114,trash_can_116 | on | 5886 | 673 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel1 / picking_up_trash_308_0 | can_of_soda_114,trash_can_116 | on | 7047 | 286 | 0 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel2 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 7806 | 33 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_113,trash_can_116 | on | 4989 | 972 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_310_0 | can_of_soda_114,trash_can_116 | on | 3759 | 1382 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel3 / picking_up_trash_312_0 | can_of_soda_113,trash_can_116 | on | 4407 | 1166 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_306_0 | can_of_soda_114,trash_can_116 | on | 6387 | 506 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_113,trash_can_116 | on | 2775 | 1077 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_114,trash_can_116 | on | 3363 | 881 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_309_0 | can_of_soda_115,trash_can_116 | on | 6002 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel6 / picking_up_trash_310_0 | can_of_soda_115,trash_can_116 | on | 7443 | 154 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel7 / picking_up_trash_314_0 | can_of_soda_113,trash_can_116 | on | 3573 | 1444 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_113,trash_can_116 | on | 5514 | 797 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_317_0 | can_of_soda_115,trash_can_116 | on | 2796 | 1703 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| picking_up_trash_sel8 / picking_up_trash_318_0 | can_of_soda_115,trash_can_116 | on | 5526 | 793 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_306_0 | radio_89 | on | 1445 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_308_0 | radio_89 | on | 1157 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel1 / turning_on_radio_310_0 | radio_89 | on | 1171 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_306_0 | radio_89 | on | 1641 | 1 | 1 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel2 / turning_on_radio_308_0 | radio_89 | on | 1870 | 1 | 1 | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel3 / turning_on_radio_301_0 | radio_89 | on | 1125 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |
| turning_on_radio_sel5 / turning_on_radio_303_0 | radio_89 | on | 1255 | 1 | None | MISSED (never within the truth stretch) | MISSED (never within the truth stretch) |

Delay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, so the on-stretch is a single frame (the terminating step).
