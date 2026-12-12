# Rollouts scored with the M2-selected so400m GC head vs the v3_joint base head -- EXPLORATORY

so400m head: siglip-so400m-p14-384 GC_mlp64_do0.5_wd0.01_ep20 refit on all non-held-out pool rows (spatial_so400m/README.md). Base: v3_joint A_mlp256 pool head, rule-v2 thresholds. Same table, same visible frames (paired by sample_id). Rollout/shadow numbers are exploratory (PROTOCOL_V3). Frames are JPEG; training was mp4.

## spatial_so400m/scores/oracle_v2_so400mGC_thrv2

Thresholds (logit): {"inside": 0.684, "open": -3.489, "toggled_on": -5.113}; paired visible frames 127883 (base 127883, so400m 127883).

### Paired per (task, predicate)

| task_name | predicate | paired_frames | pos | episodes | AUROC_base | AUROC_so400m | FPR_base | FPR_so400m | TPR_base | TPR_so400m |
|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge | inside | 752 | 0 | 1 | n/a | n/a | 0.000 | 0.000 | n/a | n/a |
| clearing_food_from_table_into_fridge | open | 195 | 0 | 1 | n/a | n/a | 0.159 | 0.026 | n/a | n/a |
| picking_up_trash | inside | 109908 | 11066 | 19 | 0.704 | 0.724 | 0.024 | 0.030 | 0.112 | 0.071 |
| turning_on_radio | toggled_on | 17028 | 7 | 14 | 0.512 | 0.668 | 0.662 | 0.918 | 0.714 | 1.000 |

### so400m per run

| run | predicate | frames | pos | neg | TPR | FPR | AUROC | episodes |
|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot | inside | 752 | 0 | 752 | n/a | 0.000 | n/a | 1 |
| clearing_food_from_table_into_fridge_pilot | open | 195 | 0 | 195 | n/a | 0.026 | n/a | 1 |
| picking_up_trash_sel1 | inside | 21280 | 973 | 20307 | 0.143 | 0.087 | 0.657 | 4 |
| picking_up_trash_sel2 | inside | 6613 | 33 | 6580 | 0.030 | 0.002 | 0.819 | 3 |
| picking_up_trash_sel3 | inside | 10217 | 2704 | 7513 | 0.014 | 0.011 | 0.789 | 3 |
| picking_up_trash_sel4 | inside | 10811 | 0 | 10811 | n/a | 0.030 | n/a | 3 |
| picking_up_trash_sel5 | inside | 13490 | 0 | 13490 | n/a | 0.026 | n/a | 5 |
| picking_up_trash_sel6 | inside | 19591 | 2619 | 16972 | 0.139 | 0.007 | 0.869 | 4 |
| picking_up_trash_sel7 | inside | 14412 | 1444 | 12968 | 0.078 | 0.006 | 0.740 | 4 |
| picking_up_trash_sel8 | inside | 13494 | 3293 | 10201 | 0.040 | 0.024 | 0.676 | 4 |
| turning_on_radio_sel1 | toggled_on | 2061 | 3 | 2058 | 1.000 | 0.901 | 0.630 | 4 |
| turning_on_radio_sel2 | toggled_on | 3041 | 2 | 3039 | 1.000 | 0.952 | 0.679 | 4 |
| turning_on_radio_sel3 | toggled_on | 4839 | 1 | 4838 | 1.000 | 0.908 | 0.377 | 6 |
| turning_on_radio_sel4 | toggled_on | 4102 | 0 | 4102 | n/a | 0.922 | n/a | 4 |
| turning_on_radio_sel5 | toggled_on | 2985 | 1 | 2984 | 1.000 | 0.906 | 0.913 | 4 |

Latch 3:0.5 false completions (atom-episodes whose truth is never on): base 29, so400m 25 (of 127 atom-episodes, 104 all-negative).

## spatial_so400m/scores/oracle_v2_so400mGC_thrpooled

Thresholds (logit): {"inside": 0.689, "open": -4.95, "toggled_on": -6.521}; paired visible frames 127883 (base 127883, so400m 127883).

### Paired per (task, predicate)

| task_name | predicate | paired_frames | pos | episodes | AUROC_base | AUROC_so400m | FPR_base | FPR_so400m | TPR_base | TPR_so400m |
|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge | inside | 752 | 0 | 1 | n/a | n/a | 0.000 | 0.000 | n/a | n/a |
| clearing_food_from_table_into_fridge | open | 195 | 0 | 1 | n/a | n/a | 0.159 | 0.108 | n/a | n/a |
| picking_up_trash | inside | 109908 | 11066 | 19 | 0.704 | 0.724 | 0.024 | 0.030 | 0.112 | 0.071 |
| turning_on_radio | toggled_on | 17028 | 7 | 14 | 0.512 | 0.668 | 0.662 | 0.966 | 0.714 | 1.000 |

### so400m per run

| run | predicate | frames | pos | neg | TPR | FPR | AUROC | episodes |
|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot | inside | 752 | 0 | 752 | n/a | 0.000 | n/a | 1 |
| clearing_food_from_table_into_fridge_pilot | open | 195 | 0 | 195 | n/a | 0.108 | n/a | 1 |
| picking_up_trash_sel1 | inside | 21280 | 973 | 20307 | 0.143 | 0.087 | 0.657 | 4 |
| picking_up_trash_sel2 | inside | 6613 | 33 | 6580 | 0.030 | 0.002 | 0.819 | 3 |
| picking_up_trash_sel3 | inside | 10217 | 2704 | 7513 | 0.014 | 0.011 | 0.789 | 3 |
| picking_up_trash_sel4 | inside | 10811 | 0 | 10811 | n/a | 0.030 | n/a | 3 |
| picking_up_trash_sel5 | inside | 13490 | 0 | 13490 | n/a | 0.026 | n/a | 5 |
| picking_up_trash_sel6 | inside | 19591 | 2619 | 16972 | 0.139 | 0.007 | 0.869 | 4 |
| picking_up_trash_sel7 | inside | 14412 | 1444 | 12968 | 0.077 | 0.006 | 0.740 | 4 |
| picking_up_trash_sel8 | inside | 13494 | 3293 | 10201 | 0.040 | 0.024 | 0.676 | 4 |
| turning_on_radio_sel1 | toggled_on | 2061 | 3 | 2058 | 1.000 | 0.950 | 0.630 | 4 |
| turning_on_radio_sel2 | toggled_on | 3041 | 2 | 3039 | 1.000 | 0.984 | 0.679 | 4 |
| turning_on_radio_sel3 | toggled_on | 4839 | 1 | 4838 | 1.000 | 0.961 | 0.377 | 6 |
| turning_on_radio_sel4 | toggled_on | 4102 | 0 | 4102 | n/a | 0.970 | n/a | 4 |
| turning_on_radio_sel5 | toggled_on | 2985 | 1 | 2984 | 1.000 | 0.960 | 0.913 | 4 |

Latch 3:0.5 false completions (atom-episodes whose truth is never on): base 29, so400m 26 (of 127 atom-episodes, 104 all-negative).

## Limits

- Exploratory; thresholds from the non-held-out LOTO pool (pooled-OOF or rule v2), not tuned on rollouts.
- Few radio positives (1 terminating frame per success); AUROC unstable there.
- JPEG (rollouts) vs mp4 (training) domain gap: see logs/verify_parity.log (JPEG-q90 cosine on training frames).
