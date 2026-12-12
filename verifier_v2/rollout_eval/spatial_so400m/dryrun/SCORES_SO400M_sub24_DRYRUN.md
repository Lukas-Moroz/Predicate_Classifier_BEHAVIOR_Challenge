# Rollouts scored with the M2-selected so400m GC head vs the v3_joint base head -- EXPLORATORY

so400m head: siglip-so400m-p14-384 GC_mlp64_do0.5_wd0.01_ep20 refit on all non-held-out pool rows (spatial_so400m/README.md). Base: v3_joint A_mlp256 pool head, rule-v2 thresholds. Same table, same visible frames (paired by sample_id). Rollout/shadow numbers are exploratory (PROTOCOL_V3). Frames are JPEG; training was mp4.

## spatial_so400m/dryrun/sub24_thrv2

Thresholds (logit): {"inside": 0.684, "open": -3.489, "toggled_on": -5.113}; paired visible frames 24 (base 127883, so400m 24).

### Paired per (task, predicate)

| task_name | predicate | paired_frames | pos | episodes | AUROC_base | AUROC_so400m | FPR_base | FPR_so400m | TPR_base | TPR_so400m |
|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge | inside | 1 | 0 | 1 | n/a | n/a | 0.000 | 0.000 | n/a | n/a |
| picking_up_trash | inside | 21 | 0 | 11 | n/a | n/a | 0.000 | 0.048 | n/a | n/a |
| turning_on_radio | toggled_on | 2 | 0 | 2 | n/a | n/a | 0.500 | 1.000 | n/a | n/a |

### so400m per run

| run | predicate | frames | pos | neg | TPR | FPR | AUROC | episodes |
|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot | inside | 1 | 0 | 1 | n/a | 0.000 | n/a | 1 |
| picking_up_trash_sel1 | inside | 5 | 0 | 5 | n/a | 0.000 | n/a | 3 |
| picking_up_trash_sel2 | inside | 2 | 0 | 2 | n/a | 0.000 | n/a | 2 |
| picking_up_trash_sel3 | inside | 1 | 0 | 1 | n/a | 0.000 | n/a | 1 |
| picking_up_trash_sel4 | inside | 3 | 0 | 3 | n/a | 0.333 | n/a | 2 |
| picking_up_trash_sel6 | inside | 4 | 0 | 4 | n/a | 0.000 | n/a | 2 |
| picking_up_trash_sel7 | inside | 5 | 0 | 5 | n/a | 0.000 | n/a | 3 |
| picking_up_trash_sel8 | inside | 1 | 0 | 1 | n/a | 0.000 | n/a | 1 |
| turning_on_radio_sel2 | toggled_on | 2 | 0 | 2 | n/a | 1.000 | n/a | 2 |

Latch 3:0.5 false completions (atom-episodes whose truth is never on): base 29, so400m 0 (of 127 atom-episodes, 127 all-negative).

## spatial_so400m/dryrun/sub24_thrpooled

Thresholds (logit): {"inside": 0.689, "open": -4.95, "toggled_on": -6.521}; paired visible frames 24 (base 127883, so400m 24).

### Paired per (task, predicate)

| task_name | predicate | paired_frames | pos | episodes | AUROC_base | AUROC_so400m | FPR_base | FPR_so400m | TPR_base | TPR_so400m |
|---|---|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge | inside | 1 | 0 | 1 | n/a | n/a | 0.000 | 0.000 | n/a | n/a |
| picking_up_trash | inside | 21 | 0 | 11 | n/a | n/a | 0.000 | 0.048 | n/a | n/a |
| turning_on_radio | toggled_on | 2 | 0 | 2 | n/a | n/a | 0.500 | 1.000 | n/a | n/a |

### so400m per run

| run | predicate | frames | pos | neg | TPR | FPR | AUROC | episodes |
|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_pilot | inside | 1 | 0 | 1 | n/a | 0.000 | n/a | 1 |
| picking_up_trash_sel1 | inside | 5 | 0 | 5 | n/a | 0.000 | n/a | 3 |
| picking_up_trash_sel2 | inside | 2 | 0 | 2 | n/a | 0.000 | n/a | 2 |
| picking_up_trash_sel3 | inside | 1 | 0 | 1 | n/a | 0.000 | n/a | 1 |
| picking_up_trash_sel4 | inside | 3 | 0 | 3 | n/a | 0.333 | n/a | 2 |
| picking_up_trash_sel6 | inside | 4 | 0 | 4 | n/a | 0.000 | n/a | 2 |
| picking_up_trash_sel7 | inside | 5 | 0 | 5 | n/a | 0.000 | n/a | 3 |
| picking_up_trash_sel8 | inside | 1 | 0 | 1 | n/a | 0.000 | n/a | 1 |
| turning_on_radio_sel2 | toggled_on | 2 | 0 | 2 | n/a | 1.000 | n/a | 2 |

Latch 3:0.5 false completions (atom-episodes whose truth is never on): base 29, so400m 0 (of 127 atom-episodes, 127 all-negative).

## Limits

- Exploratory; thresholds from the non-held-out LOTO pool (pooled-OOF or rule v2), not tuned on rollouts.
- Few radio positives (1 terminating frame per success); AUROC unstable there.
- JPEG (rollouts) vs mp4 (training) domain gap: see logs/verify_parity.log (JPEG-q90 cosine on training frames).
