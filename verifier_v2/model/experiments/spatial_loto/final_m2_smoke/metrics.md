# M2 final evaluation (SMOKE: plumbing only, val used as test_episode)

Chosen `siglip-base-p16-384:AT_attn_do0.5_wd0.01_ep20` (macro LOTO bal. acc 0.799); per-predicate thresholds (logit) {"inside": 2.4553, "open": 1.4362, "toggled_on": -12.7716} from pooled LOTO OOF.

Seen before M2: open: test_heldout_task (task 11) seen twice before (v1, v2); test_episode seen (v1, v2); inside: test_heldout_task (task 85) and test_episode unseen until now; toggled_on: test_heldout_task (task 89) and test_episode unseen until now

Slices/metrics: model/evaluate.py (bootstrap B=20, episode-level).


## inside / test_episode

episodes=3, tasks=freeze_fruit, putting_away_toys, store_produce


### inside / test_episode / all_labeled: n=6 (pos 3 / neg 3), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.333 | [0.100, 0.679] | 0.333 | [0.000, 1.000] | 0.333 | 0.333 | 1/2/2/1 |
| zeroshot_sigmoid_loto | 0.500 | [0.500, 0.500] | 0.778 | [0.500, 1.000] | – | 0.000 | 3/0/3/0 |
| zeroshot_pair_ext_loto | 0.667 | [0.550, 0.839] | 0.667 | [0.400, 1.000] | 0.667 | 0.667 | 2/1/1/2 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/3/0/3 |
| phase_lookup | 0.833 | [0.750, 1.000] | 0.833 | [0.750, 1.000] | 1.000 | 0.667 | 3/0/1/2 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/3/0/3 |

### inside / test_episode / train_filter: n=6 (pos 3 / neg 3), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.333 | - | 0.333 | - | 0.333 | 0.333 | 1/2/2/1 |
| zeroshot_sigmoid_loto | 0.500 | - | 0.778 | - | – | 0.000 | 3/0/3/0 |
| zeroshot_pair_ext_loto | 0.667 | - | 0.667 | - | 0.667 | 0.667 | 2/1/1/2 |
| elapsed_time_norm_loto | 0.500 | - | 0.500 | - | 0.500 | 1.000 | 0/3/0/3 |
| phase_lookup | 0.833 | - | 0.833 | - | 1.000 | 0.667 | 3/0/1/2 |
| majority | 0.500 | - | 0.500 | - | 0.500 | 1.000 | 0/3/0/3 |

### inside / test_episode / clean: n=6 (pos 3 / neg 3), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.333 | [0.100, 0.679] | 0.333 | [0.000, 1.000] | 0.333 | 0.333 | 1/2/2/1 |
| zeroshot_sigmoid_loto | 0.500 | [0.500, 0.500] | 0.778 | [0.500, 1.000] | – | 0.000 | 3/0/3/0 |
| zeroshot_pair_ext_loto | 0.667 | [0.550, 0.839] | 0.667 | [0.400, 1.000] | 0.667 | 0.667 | 2/1/1/2 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/3/0/3 |
| phase_lookup | 0.833 | [0.750, 1.000] | 0.833 | [0.750, 1.000] | 1.000 | 0.667 | 3/0/1/2 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/3/0/3 |

### inside / test_episode / target: n=6 (pos 3 / neg 3), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.333 | [0.100, 0.679] | 0.333 | [0.000, 1.000] | 0.333 | 0.333 | 1/2/2/1 |
| zeroshot_sigmoid_loto | 0.500 | [0.500, 0.500] | 0.778 | [0.500, 1.000] | – | 0.000 | 3/0/3/0 |
| zeroshot_pair_ext_loto | 0.667 | [0.550, 0.839] | 0.667 | [0.400, 1.000] | 0.667 | 0.667 | 2/1/1/2 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/3/0/3 |
| phase_lookup | 0.833 | [0.750, 1.000] | 0.833 | [0.750, 1.000] | 1.000 | 0.667 | 3/0/1/2 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/3/0/3 |

## open / test_episode

episodes=5, tasks=boxing_food_after_dinner, clearing_food_from_table_into_fridge, putting_away_Halloween_decorations, rearranging_kitchen_furniture, thawing_frozen_food


### open / test_episode / all_labeled: n=10 (pos 5 / neg 5), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.600 | [0.414, 0.708] | 0.600 | [0.428, 1.000] | 0.667 | 0.400 | 4/1/3/2 |
| zeroshot_pair_loto | 0.700 | [0.507, 0.909] | 0.760 | [0.667, 0.906] | 0.667 | 0.800 | 3/2/1/4 |
| zeroshot_sigmoid_loto | 0.300 | [0.000, 0.388] | 0.240 | [0.000, 0.710] | 0.375 | 0.600 | 0/5/2/3 |
| zeroshot_pair_ext_loto | 0.700 | [0.507, 0.909] | 0.760 | [0.667, 0.906] | 0.667 | 0.800 | 3/2/1/4 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.600 | [0.417, 0.888] | 0.500 | 1.000 | 0/5/0/5 |
| phase_lookup | 0.500 | [0.500, 0.500] | 0.200 | [0.000, 0.355] | 0.500 | 1.000 | 0/5/0/5 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/5/0/5 |
| v2_selected_open_only | 0.800 | [0.645, 1.000] | 0.960 | [0.944, 1.000] | 0.714 | 1.000 | 3/2/0/5 |

### open / test_episode / train_filter: n=8 (pos 4 / neg 4), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.625 | - | 0.500 | - | 0.667 | 0.500 | 3/1/2/2 |
| zeroshot_pair_loto | 0.750 | - | 0.875 | - | 0.750 | 0.750 | 3/1/1/3 |
| zeroshot_sigmoid_loto | 0.375 | - | 0.250 | - | 0.429 | 0.750 | 0/4/1/3 |
| zeroshot_pair_ext_loto | 0.750 | - | 0.875 | - | 0.750 | 0.750 | 3/1/1/3 |
| elapsed_time_norm_loto | 0.500 | - | 0.625 | - | 0.500 | 1.000 | 0/4/0/4 |
| phase_lookup | 0.500 | - | 0.250 | - | 0.500 | 1.000 | 0/4/0/4 |
| majority | 0.500 | - | 0.500 | - | 0.500 | 1.000 | 0/4/0/4 |
| v2_selected_open_only | 0.750 | - | 0.938 | - | 0.667 | 1.000 | 2/2/0/4 |

### open / test_episode / clean: n=3 (pos 2 / neg 1), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.750 | [0.500, 1.000] | 0.500 | [0.000, 1.000] | 1.000 | 0.500 | 1/0/1/1 |
| zeroshot_pair_loto | 1.000 | [1.000, 1.000] | 1.000 | [1.000, 1.000] | 1.000 | 1.000 | 1/0/0/2 |
| zeroshot_sigmoid_loto | 0.500 | [0.500, 0.500] | 0.500 | [0.000, 1.000] | 0.667 | 1.000 | 0/1/0/2 |
| zeroshot_pair_ext_loto | 1.000 | [1.000, 1.000] | 1.000 | [1.000, 1.000] | 1.000 | 1.000 | 1/0/0/2 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.750 | [0.500, 1.000] | 0.667 | 1.000 | 0/1/0/2 |
| phase_lookup | 0.500 | [0.500, 0.500] | 0.000 | [0.000, 0.000] | 0.667 | 1.000 | 0/1/0/2 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.667 | 1.000 | 0/1/0/2 |
| v2_selected_open_only | 1.000 | [1.000, 1.000] | 1.000 | [1.000, 1.000] | 1.000 | 1.000 | 1/0/0/2 |

### open / test_episode / target: n=8 (pos 5 / neg 3), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.533 | [0.250, 0.684] | 0.533 | [0.333, 1.000] | 0.667 | 0.400 | 2/1/3/2 |
| zeroshot_pair_loto | 0.733 | [0.583, 0.900] | 0.800 | [0.500, 1.000] | 0.800 | 0.800 | 2/1/1/4 |
| zeroshot_sigmoid_loto | 0.300 | [0.000, 0.388] | 0.200 | [0.000, 0.710] | 0.500 | 0.600 | 0/3/2/3 |
| zeroshot_pair_ext_loto | 0.733 | [0.583, 0.900] | 0.800 | [0.500, 1.000] | 0.800 | 0.800 | 2/1/1/4 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.800 | [0.645, 1.000] | 0.625 | 1.000 | 0/3/0/5 |
| phase_lookup | 0.500 | [0.500, 0.500] | 0.333 | [0.000, 0.500] | 0.625 | 1.000 | 0/3/0/5 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.625 | 1.000 | 0/3/0/5 |
| v2_selected_open_only | 0.667 | [0.500, 1.000] | 0.933 | [0.889, 1.000] | 0.714 | 1.000 | 1/2/0/5 |

### open / test_episode / crop_clipped: n=6 (pos 3 / neg 3), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | - | 0.556 | - | 0.500 | 0.333 | 2/1/2/1 |
| zeroshot_pair_loto | 0.667 | - | 0.778 | - | 0.667 | 0.667 | 2/1/1/2 |
| zeroshot_sigmoid_loto | 0.167 | - | 0.000 | - | 0.250 | 0.333 | 0/3/2/1 |
| zeroshot_pair_ext_loto | 0.667 | - | 0.778 | - | 0.667 | 0.667 | 2/1/1/2 |
| elapsed_time_norm_loto | 0.500 | - | 0.667 | - | 0.500 | 1.000 | 0/3/0/3 |
| phase_lookup | 0.500 | - | 0.333 | - | 0.500 | 1.000 | 0/3/0/3 |
| majority | 0.500 | - | 0.500 | - | 0.500 | 1.000 | 0/3/0/3 |
| v2_selected_open_only | 0.667 | - | 0.889 | - | 0.600 | 1.000 | 1/2/0/3 |

## toggled_on / test_episode

episodes=3, tasks=installing_a_modem, thawing_frozen_food, turning_on_radio


### toggled_on / test_episode / all_labeled: n=10 (pos 5 / neg 5), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | [0.500, 0.500] | 0.480 | [0.292, 0.792] | 0.500 | 1.000 | 0/5/0/5 |
| zeroshot_sigmoid_loto | 0.400 | [0.313, 0.500] | 0.320 | [0.228, 0.750] | 0.444 | 0.800 | 0/5/1/4 |
| zeroshot_pair_ext_loto | 0.400 | [0.309, 0.417] | 0.280 | [0.250, 0.352] | 0.400 | 0.400 | 2/3/3/2 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.840 | [0.660, 1.000] | – | 0.000 | 5/0/5/0 |
| phase_lookup | 0.700 | [0.500, 0.750] | 1.000 | [1.000, 1.000] | 0.625 | 1.000 | 2/3/0/5 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/5/0/5 |

### toggled_on / test_episode / train_filter: n=10 (pos 5 / neg 5), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | - | 0.480 | - | 0.500 | 1.000 | 0/5/0/5 |
| zeroshot_sigmoid_loto | 0.400 | - | 0.320 | - | 0.444 | 0.800 | 0/5/1/4 |
| zeroshot_pair_ext_loto | 0.400 | - | 0.280 | - | 0.400 | 0.400 | 2/3/3/2 |
| elapsed_time_norm_loto | 0.500 | - | 0.840 | - | – | 0.000 | 5/0/5/0 |
| phase_lookup | 0.700 | - | 1.000 | - | 0.625 | 1.000 | 2/3/0/5 |
| majority | 0.500 | - | 0.500 | - | 0.500 | 1.000 | 0/5/0/5 |

### toggled_on / test_episode / clean: n=4 (pos 3 / neg 1), episodes=2

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | [0.500, 0.500] | 0.333 | [0.333, 0.500] | 0.750 | 1.000 | 0/1/0/3 |
| zeroshot_sigmoid_loto | 0.333 | [0.333, 0.500] | 0.000 | [0.000, 0.000] | 0.667 | 0.667 | 0/1/1/2 |
| zeroshot_pair_ext_loto | 0.667 | [0.500, 0.667] | 1.000 | [1.000, 1.000] | 1.000 | 0.333 | 1/0/2/1 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.833 | [0.833, 1.000] | – | 0.000 | 1/0/3/0 |
| phase_lookup | 0.500 | [0.500, 0.500] | 1.000 | [1.000, 1.000] | 0.750 | 1.000 | 0/1/0/3 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.750 | 1.000 | 0/1/0/3 |

### toggled_on / test_episode / target: n=10 (pos 5 / neg 5), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | [0.500, 0.500] | 0.480 | [0.292, 0.792] | 0.500 | 1.000 | 0/5/0/5 |
| zeroshot_sigmoid_loto | 0.400 | [0.313, 0.500] | 0.320 | [0.228, 0.750] | 0.444 | 0.800 | 0/5/1/4 |
| zeroshot_pair_ext_loto | 0.400 | [0.309, 0.417] | 0.280 | [0.250, 0.352] | 0.400 | 0.400 | 2/3/3/2 |
| elapsed_time_norm_loto | 0.500 | [0.500, 0.500] | 0.840 | [0.660, 1.000] | – | 0.000 | 5/0/5/0 |
| phase_lookup | 0.700 | [0.500, 0.750] | 1.000 | [1.000, 1.000] | 0.625 | 1.000 | 2/3/0/5 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0/5/0/5 |

### toggled_on / test_episode / crop_clipped: n=5 (pos 1 / neg 4), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | - | 0.000 | - | 0.200 | 1.000 | 0/4/0/1 |
| zeroshot_sigmoid_loto | 0.500 | - | 0.250 | - | 0.200 | 1.000 | 0/4/0/1 |
| zeroshot_pair_ext_loto | 0.125 | - | 0.000 | - | 0.000 | 0.000 | 1/3/1/0 |
| elapsed_time_norm_loto | 0.500 | - | 1.000 | - | – | 0.000 | 4/0/1/0 |
| phase_lookup | 0.750 | - | 1.000 | - | 0.333 | 1.000 | 2/2/0/1 |
| majority | 0.500 | - | 0.500 | - | 0.200 | 1.000 | 0/4/0/1 |
