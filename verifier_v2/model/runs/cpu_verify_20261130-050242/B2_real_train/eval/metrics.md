# verifier_v2 evaluation

samples: `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/data/samples.parquet` (sha256 `5f29bf010251`)  
run: `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/runs/cpu_verify_20261130-050242/B2_real_train/train`

Thresholds: heads 0.5 (class-weighted BCE); zero-shot calibrated on val; baselines fit on train target rows and applied to all rows (they cannot tell objects in one frame apart). Baselines use only t_seconds / phase_name. CI = episode-level bootstrap 95% percentile. **Main number: slice `target`** (all distractors are closed); cleanest perception test: `same_model_heldout`.


## val

episodes=5, tasks=boxing_food_after_dinner, clearing_food_from_table_into_fridge, putting_away_Halloween_decorations, rearranging_kitchen_furniture, thawing_frozen_food; label -1 excluded: 20; phase names seen in train: 100.0%


### val / all_labeled: n=40 (pos 20 / neg 20), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.625 | [0.393, 0.776] | 0.815 | [0.445, 1.000] | 0.586 | 0.850 | 0.694 | 8/12/3/17 |
| linear | 0.800 | [0.520, 1.000] | 0.812 | [0.483, 1.000] | 0.800 | 0.800 | 0.800 | 16/4/4/16 |
| zeroshot_pair | 0.675 | [0.502, 0.840] | 0.657 | [0.411, 0.917] | 0.733 | 0.550 | 0.629 | 16/4/9/11 |
| zeroshot_sigmoid | 0.650 | [0.561, 0.723] | 0.615 | [0.471, 0.744] | 0.750 | 0.450 | 0.562 | 17/3/11/9 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0.667 | 0/20/0/20 |
| elapsed_time | 0.500 | [0.310, 0.718] | 0.487 | [0.287, 0.708] | 0.500 | 0.500 | 0.500 | 10/10/10/10 |
| elapsed_time_norm | 0.575 | [0.375, 0.773] | 0.641 | [0.472, 0.792] | 0.552 | 0.800 | 0.653 | 7/13/4/16 |
| phase_lookup | 0.775 | [0.581, 0.971] | 0.787 | [0.581, 1.000] | 0.704 | 0.950 | 0.809 | 12/8/1/19 |

Per task (balanced accuracy / AUROC):

| method | boxing_food_after_dinner | clearing_food_from_table_into_fridge | putting_away_Halloween_decorations | rearranging_kitchen_furniture | thawing_frozen_food |
|---|---|---|---|---|---|
| mlp | 0.250 / 0.500 | 0.625 / 1.000 | 0.750 / 1.000 | 0.500 / 1.000 | 0.679 / 0.607 |
| linear | 0.417 / 0.500 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 0.625 / 0.429 |
| zeroshot_pair | 0.500 / 0.417 | 0.375 / 0.250 | 0.750 / 1.000 | 1.000 / 1.000 | 0.625 / 0.679 |
| zeroshot_sigmoid | 0.500 / 0.667 | 0.375 / 0.250 | 0.688 / 0.750 | 0.800 / 0.600 | 0.732 / 0.786 |
| majority | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 |
| elapsed_time | 0.250 / 0.250 | 0.625 / 0.625 | 0.688 / 0.688 | 0.700 / 0.400 | 0.804 / 0.804 |
| elapsed_time_norm | 0.250 / 0.333 | 0.625 / 0.625 | 0.625 / 0.688 | 0.400 / 0.400 | 0.857 / 0.857 |
| phase_lookup | 0.500 / 0.500 | 1.000 / 1.000 | 1.000 / 1.000 | 0.900 / 1.000 | 0.857 / 0.857 |

Per object category (balanced accuracy / AUROC):

| method | cabinet | fridge | microwave |
|---|---|---|---|
| mlp | 0.500 / 0.964 | 0.875 / 0.958 | 0.500 / 1.000 |
| linear | 0.833 / 0.905 | 0.750 / 0.875 | 0.500 / 1.000 |
| zeroshot_pair | 0.690 / 0.631 | 0.500 / 0.625 | 0.750 / 1.000 |
| zeroshot_sigmoid | 0.714 / 0.708 | 0.542 / 0.500 | 0.500 / 0.500 |
| majority | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 |
| elapsed_time | 0.304 / 0.277 | 0.792 / 0.792 | 1.000 / 1.000 |
| elapsed_time_norm | 0.399 / 0.467 | 0.917 / 0.917 | 0.750 / 0.750 |
| phase_lookup | 0.714 / 0.732 | 0.917 / 0.917 | 0.750 / 0.750 |

### val / train_filter: n=39 (pos 20 / neg 19), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.636 | – | 0.821 | – | 0.607 | 0.850 | 0.708 | 8/11/3/17 |
| linear | 0.821 | – | 0.818 | – | 0.842 | 0.800 | 0.821 | 16/3/4/16 |
| zeroshot_pair | 0.696 | – | 0.682 | – | 0.786 | 0.550 | 0.647 | 16/3/9/11 |
| zeroshot_sigmoid | 0.646 | – | 0.597 | – | 0.750 | 0.450 | 0.562 | 16/3/11/9 |
| majority | 0.500 | – | 0.500 | – | 0.513 | 1.000 | 0.678 | 0/19/0/20 |
| elapsed_time | 0.513 | – | 0.500 | – | 0.526 | 0.500 | 0.513 | 10/9/10/10 |
| elapsed_time_norm | 0.584 | – | 0.654 | – | 0.571 | 0.800 | 0.667 | 7/12/4/16 |
| phase_lookup | 0.791 | – | 0.804 | – | 0.731 | 0.950 | 0.826 | 12/7/1/19 |

### val / clean: n=17 (pos 10 / neg 7), episodes=4

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.614 | [0.250, 0.688] | 0.871 | [0.417, 1.000] | 0.667 | 0.800 | 0.727 | 3/4/2/8 |
| linear | 0.900 | [0.500, 1.000] | 0.857 | [0.333, 1.000] | 1.000 | 0.800 | 0.889 | 7/0/2/8 |
| zeroshot_pair | 0.779 | [0.667, 0.917] | 0.843 | [0.667, 1.000] | 0.875 | 0.700 | 0.778 | 6/1/3/7 |
| zeroshot_sigmoid | 0.657 | [0.500, 0.878] | 0.500 | [0.222, 0.925] | 0.750 | 0.600 | 0.667 | 5/2/4/6 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.588 | 1.000 | 0.741 | 0/7/0/10 |
| elapsed_time | 0.557 | [0.250, 0.875] | 0.514 | [0.125, 0.863] | 0.667 | 0.400 | 0.500 | 5/2/6/4 |
| elapsed_time_norm | 0.614 | [0.333, 0.772] | 0.636 | [0.333, 0.812] | 0.667 | 0.800 | 0.727 | 3/4/2/8 |
| phase_lookup | 0.879 | [0.750, 1.000] | 0.921 | [0.831, 1.000] | 0.900 | 0.900 | 0.900 | 6/1/1/9 |

### val / target: n=28 (pos 20 / neg 8), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.800 | [0.412, 0.962] | 0.831 | [0.357, 0.949] | 0.895 | 0.850 | 0.872 | 6/2/3/17 |
| linear | 0.775 | [0.412, 0.942] | 0.756 | [0.357, 0.917] | 0.889 | 0.800 | 0.842 | 6/2/4/16 |
| zeroshot_pair | 0.650 | [0.238, 0.821] | 0.706 | [0.042, 0.949] | 0.846 | 0.550 | 0.667 | 6/2/9/11 |
| zeroshot_sigmoid | 0.600 | [0.538, 0.714] | 0.575 | [0.510, 0.774] | 0.818 | 0.450 | 0.581 | 6/2/11/9 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.714 | 1.000 | 0.833 | 0/8/0/20 |
| elapsed_time | 0.562 | [0.202, 0.745] | 0.562 | [0.202, 0.745] | 0.769 | 0.500 | 0.606 | 5/3/10/10 |
| elapsed_time_norm | 0.650 | [0.343, 0.789] | 0.688 | [0.343, 0.815] | 0.800 | 0.800 | 0.800 | 4/4/4/16 |
| phase_lookup | 0.725 | [0.429, 0.833] | 0.731 | [0.429, 0.833] | 0.826 | 0.950 | 0.884 | 4/4/1/19 |

Per task (balanced accuracy / AUROC):

| method | boxing_food_after_dinner | clearing_food_from_table_into_fridge | putting_away_Halloween_decorations | rearranging_kitchen_furniture | thawing_frozen_food |
|---|---|---|---|---|---|
| mlp | 0.250 / 0.500 | – / – | – / – | – / – | 0.750 / 0.667 |
| linear | 0.250 / 0.500 | – / – | – / – | – / – | 0.625 / 0.458 |
| zeroshot_pair | 0.250 / 0.250 | – / – | – / – | – / – | 0.625 / 0.750 |
| zeroshot_sigmoid | 0.500 / 0.500 | – / – | – / – | – / – | 0.708 / 0.792 |
| majority | 0.500 / 0.500 | – / – | – / – | – / – | 0.500 / 0.500 |
| elapsed_time | 0.250 / 0.250 | – / – | – / – | – / – | 0.792 / 0.792 |
| elapsed_time_norm | 0.250 / 0.250 | – / – | – / – | – / – | 0.833 / 0.833 |
| phase_lookup | 0.500 / 0.500 | – / – | – / – | – / – | 0.833 / 0.833 |

Per object category (balanced accuracy / AUROC):

| method | cabinet | fridge | microwave |
|---|---|---|---|
| mlp | 0.500 / 0.786 | 0.875 / 0.950 | 0.500 / 1.000 |
| linear | 0.500 / 0.500 | 0.750 / 0.850 | 0.500 / 1.000 |
| zeroshot_pair | 0.357 / 0.071 | 0.500 / 0.650 | 0.750 / 1.000 |
| zeroshot_sigmoid | 0.714 / 0.786 | 0.525 / 0.400 | 0.500 / 1.000 |
| majority | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 |
| elapsed_time | 0.179 / 0.179 | 0.775 / 0.775 | 1.000 / 1.000 |
| elapsed_time_norm | 0.357 / 0.357 | 0.900 / 0.900 | 0.500 / 0.500 |
| phase_lookup | 0.464 / 0.464 | 0.900 / 0.900 | 0.500 / 0.500 |

### val / crop_clipped: n=22 (pos 10 / neg 12), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.658 | – | 0.750 | – | 0.562 | 0.900 | 0.692 | 5/7/1/9 |
| linear | 0.733 | – | 0.783 | – | 0.667 | 0.800 | 0.727 | 8/4/2/8 |
| zeroshot_pair | 0.575 | – | 0.508 | – | 0.571 | 0.400 | 0.471 | 9/3/6/4 |
| zeroshot_sigmoid | 0.608 | – | 0.675 | – | 0.750 | 0.300 | 0.429 | 11/1/7/3 |
| majority | 0.500 | – | 0.500 | – | 0.455 | 1.000 | 0.625 | 0/12/0/10 |
| elapsed_time | 0.467 | – | 0.467 | – | 0.429 | 0.600 | 0.500 | 4/8/4/6 |
| elapsed_time_norm | 0.567 | – | 0.667 | – | 0.500 | 0.800 | 0.615 | 4/8/2/8 |
| phase_lookup | 0.708 | – | 0.708 | – | 0.588 | 1.000 | 0.741 | 5/7/0/10 |

## test_episode

episodes=7, tasks=boxing_food_after_dinner, clearing_food_from_table_into_fridge, putting_away_Halloween_decorations, rearranging_kitchen_furniture, thawing_frozen_food; label -1 excluded: 20; phase names seen in train: 92.5%


### test_episode / all_labeled: n=40 (pos 20 / neg 20), episodes=7

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.550 | [0.382, 0.685] | 0.710 | [0.413, 0.922] | 0.536 | 0.750 | 0.625 | 7/13/5/15 |
| linear | 0.700 | [0.479, 0.853] | 0.740 | [0.476, 0.900] | 0.667 | 0.800 | 0.727 | 12/8/4/16 |
| zeroshot_pair | 0.675 | [0.428, 0.868] | 0.705 | [0.490, 0.875] | 0.706 | 0.600 | 0.649 | 15/5/8/12 |
| zeroshot_sigmoid | 0.625 | [0.550, 0.697] | 0.682 | [0.562, 0.783] | 0.778 | 0.350 | 0.483 | 18/2/13/7 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0.667 | 0/20/0/20 |
| elapsed_time | 0.750 | [0.594, 0.899] | 0.762 | [0.627, 0.914] | 0.727 | 0.800 | 0.762 | 14/6/4/16 |
| elapsed_time_norm | 0.550 | [0.392, 0.686] | 0.530 | [0.384, 0.682] | 0.536 | 0.750 | 0.625 | 7/13/5/15 |
| phase_lookup | 0.675 | [0.494, 0.788] | 0.718 | [0.549, 0.812] | 0.684 | 0.650 | 0.667 | 14/6/7/13 |

Per task (balanced accuracy / AUROC):

| method | boxing_food_after_dinner | clearing_food_from_table_into_fridge | putting_away_Halloween_decorations | rearranging_kitchen_furniture | thawing_frozen_food |
|---|---|---|---|---|---|
| mlp | 0.667 / 0.333 | 0.000 / 0.000 | 0.714 / 1.000 | 0.643 / 1.000 | 0.375 / 0.250 |
| linear | 0.167 / 0.333 | 0.750 / 0.500 | 0.786 / 0.857 | 0.857 / 1.000 | 0.625 / 0.375 |
| zeroshot_pair | 0.167 / 0.167 | 0.500 / 0.500 | 0.857 / 0.857 | 0.929 / 0.893 | 0.500 / 1.000 |
| zeroshot_sigmoid | 0.500 / 0.500 | 0.750 / 0.500 | 0.500 / 0.679 | 0.670 / 0.661 | 0.625 / 1.000 |
| majority | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 |
| elapsed_time | 0.833 / 0.833 | 1.000 / 1.000 | 0.661 / 0.661 | 0.732 / 0.759 | 0.875 / 0.875 |
| elapsed_time_norm | 0.500 / 0.500 | 0.500 / 0.500 | 0.732 / 0.696 | 0.384 / 0.393 | 0.625 / 0.750 |
| phase_lookup | 0.333 / 0.667 | 1.000 / 1.000 | 0.857 / 0.857 | 0.607 / 0.536 | 0.625 / 0.688 |

Per object category (balanced accuracy / AUROC):

| method | cabinet | fridge | microwave |
|---|---|---|---|
| mlp | 0.538 / 0.936 | 0.631 / 0.738 | 0.500 / 1.000 |
| linear | 0.692 / 0.878 | 0.786 / 0.786 | 0.500 / 1.000 |
| zeroshot_pair | 0.808 / 0.801 | 0.500 / 0.857 | 0.500 / 1.000 |
| zeroshot_sigmoid | 0.670 / 0.673 | 0.571 / 0.952 | 0.500 / 0.000 |
| majority | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 |
| elapsed_time | 0.683 / 0.699 | 0.917 / 0.917 | 0.500 / 0.500 |
| elapsed_time_norm | 0.526 / 0.510 | 0.595 / 0.643 | 0.500 / 0.000 |
| phase_lookup | 0.679 / 0.737 | 0.619 / 0.619 | 1.000 / 1.000 |

### test_episode / train_filter: n=39 (pos 20 / neg 19), episodes=7

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.559 | – | 0.716 | – | 0.556 | 0.750 | 0.638 | 7/12/5/15 |
| linear | 0.689 | – | 0.737 | – | 0.667 | 0.800 | 0.727 | 11/8/4/16 |
| zeroshot_pair | 0.695 | – | 0.737 | – | 0.750 | 0.600 | 0.667 | 15/4/8/12 |
| zeroshot_sigmoid | 0.622 | – | 0.700 | – | 0.778 | 0.350 | 0.483 | 17/2/13/7 |
| majority | 0.500 | – | 0.500 | – | 0.513 | 1.000 | 0.678 | 0/19/0/20 |
| elapsed_time | 0.742 | – | 0.759 | – | 0.727 | 0.800 | 0.762 | 13/6/4/16 |
| elapsed_time_norm | 0.559 | – | 0.543 | – | 0.556 | 0.750 | 0.638 | 7/12/5/15 |
| phase_lookup | 0.667 | – | 0.705 | – | 0.684 | 0.650 | 0.667 | 13/6/7/13 |

### test_episode / clean: n=22 (pos 10 / neg 12), episodes=6

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.558 | [0.263, 0.762] | 0.683 | [0.262, 0.910] | 0.500 | 0.700 | 0.583 | 5/7/3/7 |
| linear | 0.600 | [0.386, 0.767] | 0.675 | [0.362, 0.863] | 0.538 | 0.700 | 0.609 | 6/6/3/7 |
| zeroshot_pair | 0.708 | [0.476, 0.945] | 0.742 | [0.500, 0.991] | 0.833 | 0.500 | 0.625 | 11/1/5/5 |
| zeroshot_sigmoid | 0.708 | [0.571, 0.840] | 0.758 | [0.505, 0.881] | 0.833 | 0.500 | 0.625 | 11/1/5/5 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.455 | 1.000 | 0.625 | 0/12/0/10 |
| elapsed_time | 0.775 | [0.571, 0.917] | 0.775 | [0.571, 0.917] | 0.727 | 0.800 | 0.762 | 9/3/2/8 |
| elapsed_time_norm | 0.700 | [0.478, 0.857] | 0.675 | [0.428, 0.835] | 0.600 | 0.900 | 0.720 | 6/6/1/9 |
| phase_lookup | 0.825 | [0.585, 0.950] | 0.854 | [0.696, 0.950] | 0.750 | 0.900 | 0.818 | 9/3/1/9 |

### test_episode / target: n=24 (pos 20 / neg 4), episodes=7

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.625 | [0.409, 0.761] | 0.625 | [0.398, 0.763] | 0.882 | 0.750 | 0.811 | 2/2/5/15 |
| linear | 0.650 | [0.454, 0.902] | 0.500 | [0.000, 0.805] | 0.889 | 0.800 | 0.842 | 2/2/4/16 |
| zeroshot_pair | 0.675 | [0.409, 0.953] | 0.700 | [0.474, 1.000] | 0.923 | 0.600 | 0.727 | 3/1/8/12 |
| zeroshot_sigmoid | 0.675 | [0.579, 0.778] | 0.838 | [0.656, 1.000] | 1.000 | 0.350 | 0.519 | 4/0/13/7 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.833 | 1.000 | 0.909 | 0/4/0/20 |
| elapsed_time | 0.650 | [0.394, 0.875] | 0.662 | [0.394, 0.925] | 0.889 | 0.800 | 0.842 | 2/2/4/16 |
| elapsed_time_norm | 0.500 | [0.305, 0.883] | 0.537 | [0.288, 0.976] | 0.833 | 0.750 | 0.789 | 1/3/5/15 |
| phase_lookup | 0.450 | [0.309, 0.518] | 0.481 | [0.309, 0.605] | 0.812 | 0.650 | 0.722 | 1/3/7/13 |

Per task (balanced accuracy / AUROC):

| method | boxing_food_after_dinner | clearing_food_from_table_into_fridge | putting_away_Halloween_decorations | rearranging_kitchen_furniture | thawing_frozen_food |
|---|---|---|---|---|---|
| mlp | 0.750 / 0.500 | – / – | 0.500 / 1.000 | – / – | 0.625 / 0.500 |
| linear | 0.250 / 0.500 | – / – | 0.500 / 0.000 | – / – | 0.875 / 0.750 |
| zeroshot_pair | 0.250 / 0.250 | – / – | 1.000 / 1.000 | – / – | 0.500 / 1.000 |
| zeroshot_sigmoid | 0.500 / 0.500 | – / – | 0.500 / 0.750 | – / – | 0.625 / 1.000 |
| majority | 0.500 / 0.500 | – / – | 0.500 / 0.500 | – / – | 0.500 / 0.500 |
| elapsed_time | 0.750 / 0.750 | – / – | 0.375 / 0.375 | – / – | 0.875 / 0.875 |
| elapsed_time_norm | 0.500 / 0.500 | – / – | 0.875 / 1.000 | – / – | 0.375 / 0.625 |
| phase_lookup | 0.250 / 0.500 | – / – | 0.500 / 0.500 | – / – | 0.375 / 0.375 |

Per object category (balanced accuracy / AUROC):

| method | cabinet | fridge | microwave |
|---|---|---|---|
| mlp | 0.500 / 0.583 | 0.714 / 0.786 | – / – |
| linear | 0.500 / 0.208 | 0.786 / 0.786 | – / – |
| zeroshot_pair | 0.750 / 0.583 | 0.500 / 0.857 | – / – |
| zeroshot_sigmoid | 0.708 / 0.750 | 0.571 / 1.000 | – / – |
| majority | 0.500 / 0.500 | 0.500 / 0.500 | – / – |
| elapsed_time | 0.625 / 0.646 | 0.750 / 0.750 | – / – |
| elapsed_time_norm | 0.583 / 0.583 | 0.429 / 0.643 | – / – |
| phase_lookup | 0.583 / 0.625 | 0.286 / 0.286 | – / – |

### test_episode / crop_clipped: n=18 (pos 10 / neg 8), episodes=7

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.525 | – | 0.775 | – | 0.571 | 0.800 | 0.667 | 2/6/2/8 |
| linear | 0.825 | – | 0.838 | – | 0.818 | 0.900 | 0.857 | 6/2/1/9 |
| zeroshot_pair | 0.600 | – | 0.588 | – | 0.636 | 0.700 | 0.667 | 4/4/3/7 |
| zeroshot_sigmoid | 0.537 | – | 0.588 | – | 0.667 | 0.200 | 0.308 | 7/1/8/2 |
| majority | 0.500 | – | 0.500 | – | 0.556 | 1.000 | 0.714 | 0/8/0/10 |
| elapsed_time | 0.713 | – | 0.731 | – | 0.727 | 0.800 | 0.762 | 5/3/2/8 |
| elapsed_time_norm | 0.362 | – | 0.369 | – | 0.462 | 0.600 | 0.522 | 1/7/4/6 |
| phase_lookup | 0.512 | – | 0.512 | – | 0.571 | 0.400 | 0.471 | 5/3/6/4 |

## test_heldout_task

episodes=8, tasks=putting_dishes_away_after_cleaning; label -1 excluded: 20; phase names seen in train: 100.0%


### test_heldout_task / all_labeled: n=40 (pos 20 / neg 20), episodes=8

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.575 | [0.500, 0.635] | 0.623 | [0.368, 0.803] | 0.541 | 1.000 | 0.702 | 3/17/0/20 |
| linear | 0.500 | [0.258, 0.667] | 0.532 | [0.276, 0.715] | 0.500 | 0.500 | 0.500 | 10/10/10/10 |
| zeroshot_pair | 0.575 | [0.473, 0.661] | 0.700 | [0.462, 0.854] | 0.545 | 0.900 | 0.679 | 5/15/2/18 |
| zeroshot_sigmoid | 0.475 | [0.412, 0.506] | 0.585 | [0.424, 0.769] | 0.333 | 0.050 | 0.087 | 18/2/19/1 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0.667 | 0/20/0/20 |
| elapsed_time | 0.500 | [0.253, 0.657] | 0.500 | [0.253, 0.657] | 0.500 | 0.400 | 0.444 | 12/8/12/8 |
| elapsed_time_norm | 0.525 | [0.442, 0.618] | 0.465 | [0.354, 0.574] | 0.515 | 0.850 | 0.642 | 4/16/3/17 |
| phase_lookup | 0.400 | [0.264, 0.536] | 0.352 | [0.150, 0.615] | 0.300 | 0.150 | 0.200 | 13/7/17/3 |

Per task (balanced accuracy / AUROC):

| method | putting_dishes_away_after_cleaning |
|---|---|
| mlp | 0.575 / 0.623 |
| linear | 0.500 / 0.532 |
| zeroshot_pair | 0.575 / 0.700 |
| zeroshot_sigmoid | 0.475 / 0.585 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.500 / 0.500 |
| elapsed_time_norm | 0.525 / 0.465 |
| phase_lookup | 0.400 / 0.352 |

Per object category (balanced accuracy / AUROC):

| method | cabinet | fridge | microwave |
|---|---|---|---|
| mlp | 0.500 / 0.534 | – / – | – / – |
| linear | 0.438 / 0.428 | – / – | – / – |
| zeroshot_pair | 0.512 / 0.650 | – / – | – / – |
| zeroshot_sigmoid | 0.494 / 0.584 | – / – | – / – |
| majority | 0.500 / 0.500 | – / – | – / – |
| elapsed_time | 0.481 / 0.481 | – / – | – / – |
| elapsed_time_norm | 0.550 / 0.494 | – / – | – / – |
| phase_lookup | 0.419 / 0.375 | – / – | – / – |

### test_heldout_task / train_filter: n=35 (pos 19 / neg 16), episodes=8

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.594 | – | 0.645 | – | 0.594 | 1.000 | 0.745 | 3/13/0/19 |
| linear | 0.482 | – | 0.490 | – | 0.526 | 0.526 | 0.526 | 7/9/9/10 |
| zeroshot_pair | 0.604 | – | 0.740 | – | 0.607 | 0.895 | 0.723 | 5/11/2/17 |
| zeroshot_sigmoid | 0.495 | – | 0.599 | – | 0.500 | 0.053 | 0.095 | 15/1/18/1 |
| majority | 0.500 | – | 0.500 | – | 0.543 | 1.000 | 0.704 | 0/16/0/19 |
| elapsed_time | 0.492 | – | 0.492 | – | 0.533 | 0.421 | 0.471 | 9/7/11/8 |
| elapsed_time_norm | 0.572 | – | 0.513 | – | 0.586 | 0.895 | 0.708 | 4/12/2/17 |
| phase_lookup | 0.391 | – | 0.303 | – | 0.333 | 0.158 | 0.214 | 10/6/16/3 |

### test_heldout_task / clean: n=11 (pos 7 / neg 4), episodes=7

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.625 | [0.500, 1.000] | 0.357 | [0.000, 1.000] | 0.700 | 1.000 | 0.824 | 1/3/0/7 |
| linear | 0.464 | [0.000, 0.875] | 0.500 | [0.000, 1.000] | 0.600 | 0.429 | 0.500 | 2/2/4/3 |
| zeroshot_pair | 0.554 | [0.250, 1.000] | 0.643 | [0.163, 1.000] | 0.667 | 0.857 | 0.750 | 1/3/1/6 |
| zeroshot_sigmoid | 0.571 | [0.500, 0.800] | 0.821 | [0.480, 1.000] | 1.000 | 0.143 | 0.250 | 4/0/6/1 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.636 | 1.000 | 0.778 | 0/4/0/7 |
| elapsed_time | 0.607 | [0.163, 0.955] | 0.607 | [0.163, 0.955] | 0.714 | 0.714 | 0.714 | 2/2/2/5 |
| elapsed_time_norm | 0.500 | [0.500, 0.500] | 0.429 | [0.250, 0.500] | 0.636 | 1.000 | 0.778 | 0/4/0/7 |
| phase_lookup | 0.250 | [0.000, 0.500] | 0.357 | [0.000, 0.800] | 0.000 | 0.000 | 0.000 | 2/2/7/0 |

### test_heldout_task / target: n=20 (pos 20 / neg 0), episodes=8

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | – | [–, –] | – | [–, –] | 1.000 | 1.000 | 1.000 | 0/0/0/20 |
| linear | – | [–, –] | – | [–, –] | 1.000 | 0.500 | 0.667 | 0/0/10/10 |
| zeroshot_pair | – | [–, –] | – | [–, –] | 1.000 | 0.900 | 0.947 | 0/0/2/18 |
| zeroshot_sigmoid | – | [–, –] | – | [–, –] | 1.000 | 0.050 | 0.095 | 0/0/19/1 |
| majority | – | [–, –] | – | [–, –] | 1.000 | 1.000 | 1.000 | 0/0/0/20 |
| elapsed_time | – | [–, –] | – | [–, –] | 1.000 | 0.400 | 0.571 | 0/0/12/8 |
| elapsed_time_norm | – | [–, –] | – | [–, –] | 1.000 | 0.850 | 0.919 | 0/0/3/17 |
| phase_lookup | – | [–, –] | – | [–, –] | 1.000 | 0.150 | 0.261 | 0/0/17/3 |

Per task (balanced accuracy / AUROC):

| method | putting_dishes_away_after_cleaning |
|---|---|
| mlp | – / – |
| linear | – / – |
| zeroshot_pair | – / – |
| zeroshot_sigmoid | – / – |
| majority | – / – |
| elapsed_time | – / – |
| elapsed_time_norm | – / – |
| phase_lookup | – / – |

Per object category (balanced accuracy / AUROC):

| method | cabinet |
|---|---|
| mlp | – / – |
| linear | – / – |
| zeroshot_pair | – / – |
| zeroshot_sigmoid | – / – |
| majority | – / – |
| elapsed_time | – / – |
| elapsed_time_norm | – / – |
| phase_lookup | – / – |

### test_heldout_task / same_model_heldout: n=27 (pos 20 / neg 7), episodes=8

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.500 | [0.500, 0.500] | 0.657 | [0.305, 0.910] | 0.741 | 1.000 | 0.851 | 0/7/0/20 |
| linear | 0.679 | [0.375, 0.857] | 0.793 | [0.416, 1.000] | 0.909 | 0.500 | 0.645 | 6/1/10/10 |
| zeroshot_pair | 0.450 | [0.382, 0.500] | 0.579 | [0.278, 0.827] | 0.720 | 0.900 | 0.800 | 0/7/2/18 |
| zeroshot_sigmoid | 0.454 | [0.341, 0.500] | 0.457 | [0.285, 0.745] | 0.500 | 0.050 | 0.091 | 6/1/19/1 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.741 | 1.000 | 0.851 | 0/7/0/20 |
| elapsed_time | 0.486 | [0.250, 0.676] | 0.486 | [0.250, 0.676] | 0.727 | 0.400 | 0.516 | 4/3/12/8 |
| elapsed_time_norm | 0.496 | [0.367, 0.715] | 0.432 | [0.289, 0.667] | 0.739 | 0.850 | 0.791 | 1/6/3/17 |
| phase_lookup | 0.432 | [0.170, 0.601] | 0.446 | [0.125, 0.746] | 0.600 | 0.150 | 0.240 | 5/2/17/3 |

### test_heldout_task / crop_clipped: n=26 (pos 13 / neg 13), episodes=8

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.538 | – | 0.680 | – | 0.520 | 1.000 | 0.684 | 1/12/0/13 |
| linear | 0.500 | – | 0.527 | – | 0.500 | 0.538 | 0.519 | 6/7/6/7 |
| zeroshot_pair | 0.538 | – | 0.698 | – | 0.522 | 0.923 | 0.667 | 2/11/1/12 |
| zeroshot_sigmoid | 0.423 | – | 0.515 | – | 0.000 | 0.000 | 0.000 | 11/2/13/0 |
| majority | 0.500 | – | 0.500 | – | 0.500 | 1.000 | 0.667 | 0/13/0/13 |
| elapsed_time | 0.423 | – | 0.423 | – | 0.375 | 0.231 | 0.286 | 8/5/10/3 |
| elapsed_time_norm | 0.538 | – | 0.485 | – | 0.526 | 0.769 | 0.625 | 4/9/3/10 |
| phase_lookup | 0.423 | – | 0.376 | – | 0.375 | 0.231 | 0.286 | 8/5/10/3 |

Notes: balanced accuracy is undefined (–) on single-class slices (e.g. distractor-only). phase_lookup falls back to the train prior for phase names never seen in train, so on test_heldout_task it degrades toward majority where the held-out task's phase names differ. elapsed_time_norm divides by the evaluated episode's own maximum t_seconds.

