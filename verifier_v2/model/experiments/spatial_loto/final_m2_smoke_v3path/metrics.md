# M2 final evaluation (SMOKE: plumbing only, val used as test_episode)

Chosen `v3_joint:A_linear_wd0.0001_ep5` (macro LOTO bal. acc 0.799); per-predicate thresholds (logit) {"inside": 0.3159, "open": -0.7397, "toggled_on": -1.3095} from pooled LOTO OOF.

Seen before M2: open: test_heldout_task (task 11) seen twice before (v1, v2); test_episode seen (v1, v2); inside: test_heldout_task (task 85) and test_episode unseen until now; toggled_on: test_heldout_task (task 89) and test_episode unseen until now

Slices/metrics: model/evaluate.py (bootstrap B=20, episode-level).


## inside / test_episode

episodes=6, tasks=boxing_food_after_dinner, freeze_fruit, halve_an_egg, putting_away_toys, store_produce, thawing_frozen_food


### inside / test_episode / all_labeled: n=3616 (pos 720 / neg 2896), episodes=6

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.662 | [0.604, 0.732] | 0.848 | [0.803, 0.877] | 0.519 | 0.422 | 2614/282/416/304 |
| zeroshot_sigmoid_loto | 0.674 | [0.642, 0.756] | 0.706 | [0.658, 0.825] | 0.331 | 0.697 | 1882/1014/218/502 |
| elapsed_time_norm_loto | 0.673 | [0.632, 0.738] | 0.708 | [0.574, 0.895] | 0.681 | 0.392 | 2764/132/438/282 |
| phase_lookup | 0.670 | [0.555, 0.792] | 0.695 | [0.562, 0.858] | 0.387 | 0.560 | 2258/638/317/403 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 2896/0/720/0 |

### inside / test_episode / train_filter: n=3616 (pos 720 / neg 2896), episodes=6

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.662 | - | 0.848 | - | 0.519 | 0.422 | 2614/282/416/304 |
| zeroshot_sigmoid_loto | 0.674 | - | 0.706 | - | 0.331 | 0.697 | 1882/1014/218/502 |
| elapsed_time_norm_loto | 0.673 | - | 0.708 | - | 0.681 | 0.392 | 2764/132/438/282 |
| phase_lookup | 0.670 | - | 0.695 | - | 0.387 | 0.560 | 2258/638/317/403 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 2896/0/720/0 |

### inside / test_episode / clean: n=3604 (pos 714 / neg 2890), episodes=6

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.661 | [0.603, 0.730] | 0.848 | [0.803, 0.876] | 0.515 | 0.419 | 2608/282/415/299 |
| zeroshot_sigmoid_loto | 0.673 | [0.642, 0.755] | 0.705 | [0.658, 0.826] | 0.330 | 0.695 | 1881/1009/218/496 |
| elapsed_time_norm_loto | 0.672 | [0.633, 0.741] | 0.706 | [0.572, 0.895] | 0.678 | 0.389 | 2758/132/436/278 |
| phase_lookup | 0.668 | [0.551, 0.791] | 0.693 | [0.558, 0.858] | 0.384 | 0.556 | 2254/636/317/397 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 2890/0/714/0 |

### inside / test_episode / target: n=2982 (pos 720 / neg 2262), episodes=6

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.652 | [0.601, 0.702] | 0.823 | [0.739, 0.863] | 0.532 | 0.422 | 1995/267/416/304 |
| zeroshot_sigmoid_loto | 0.669 | [0.642, 0.734] | 0.706 | [0.666, 0.803] | 0.382 | 0.697 | 1449/813/218/502 |
| elapsed_time_norm_loto | 0.675 | [0.637, 0.747] | 0.706 | [0.574, 0.891] | 0.750 | 0.392 | 2168/94/438/282 |
| phase_lookup | 0.676 | [0.558, 0.804] | 0.685 | [0.560, 0.848] | 0.462 | 0.560 | 1793/469/317/403 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 2262/0/720/0 |

### inside / test_episode / hard_near_threshold: n=12 (pos 6 / neg 6), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.917 | - | 0.889 | - | 1.000 | 0.833 | 6/0/1/5 |
| zeroshot_sigmoid_loto | 0.583 | - | 0.361 | - | 0.545 | 1.000 | 1/5/0/6 |
| elapsed_time_norm_loto | 0.833 | - | 0.917 | - | 1.000 | 0.667 | 6/0/2/4 |
| phase_lookup | 0.833 | - | 0.833 | - | 0.750 | 1.000 | 4/2/0/6 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 6/0/6/0 |

## open / test_episode

episodes=5, tasks=boxing_food_after_dinner, clearing_food_from_table_into_fridge, putting_away_Halloween_decorations, rearranging_kitchen_furniture, thawing_frozen_food


### open / test_episode / all_labeled: n=7369 (pos 2710 / neg 4659), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.748 | [0.686, 0.821] | 0.940 | [0.877, 0.987] | 0.537 | 0.997 | 2325/2334/7/2703 |
| zeroshot_pair_loto | 0.617 | [0.511, 0.685] | 0.663 | [0.530, 0.765] | 0.456 | 0.769 | 2170/2489/626/2084 |
| zeroshot_sigmoid_loto | 0.599 | [0.557, 0.613] | 0.624 | [0.580, 0.645] | 0.441 | 0.752 | 2076/2583/671/2039 |
| elapsed_time_norm_loto | 0.615 | [0.598, 0.665] | 0.711 | [0.662, 0.720] | 0.605 | 0.372 | 4000/659/1701/1009 |
| phase_lookup | 0.692 | [0.640, 0.803] | 0.765 | [0.669, 0.907] | 0.507 | 0.884 | 2332/2327/314/2396 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 4659/0/2710/0 |
| v2_selected_open_only | 0.777 | [0.716, 0.847] | 0.963 | [0.916, 0.991] | 0.570 | 0.986 | 2646/2013/39/2671 |

### open / test_episode / train_filter: n=6997 (pos 2684 / neg 4313), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.744 | - | 0.943 | - | 0.549 | 0.997 | 2114/2199/7/2677 |
| zeroshot_pair_loto | 0.622 | - | 0.670 | - | 0.476 | 0.774 | 2024/2289/606/2078 |
| zeroshot_sigmoid_loto | 0.600 | - | 0.623 | - | 0.459 | 0.756 | 1919/2394/656/2028 |
| elapsed_time_norm_loto | 0.622 | - | 0.719 | - | 0.640 | 0.374 | 3748/565/1680/1004 |
| phase_lookup | 0.702 | - | 0.768 | - | 0.534 | 0.884 | 2243/2070/312/2372 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 4313/0/2684/0 |
| v2_selected_open_only | 0.778 | - | 0.968 | - | 0.587 | 0.988 | 2450/1863/32/2652 |

### open / test_episode / clean: n=3187 (pos 1025 / neg 2162), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.864 | [0.795, 0.911] | 0.981 | [0.936, 0.999] | 0.638 | 0.995 | 1583/579/5/1020 |
| zeroshot_pair_loto | 0.690 | [0.495, 0.759] | 0.766 | [0.488, 0.987] | 0.465 | 0.835 | 1178/984/169/856 |
| zeroshot_sigmoid_loto | 0.615 | [0.522, 0.693] | 0.665 | [0.541, 0.772] | 0.389 | 0.906 | 701/1461/96/929 |
| elapsed_time_norm_loto | 0.616 | [0.568, 0.702] | 0.752 | [0.696, 0.783] | 0.560 | 0.370 | 1864/298/646/379 |
| phase_lookup | 0.767 | [0.731, 0.825] | 0.812 | [0.788, 0.876] | 0.567 | 0.836 | 1507/655/168/857 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 2162/0/1025/0 |
| v2_selected_open_only | 0.877 | [0.800, 0.937] | 0.986 | [0.950, 1.000] | 0.672 | 0.980 | 1672/490/20/1005 |

### open / test_episode / target: n=4828 (pos 2710 / neg 2118), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.609 | [0.531, 0.664] | 0.911 | [0.842, 0.968] | 0.621 | 0.997 | 466/1652/7/2703 |
| zeroshot_pair_loto | 0.688 | [0.555, 0.770] | 0.714 | [0.557, 0.840] | 0.714 | 0.769 | 1285/833/626/2084 |
| zeroshot_sigmoid_loto | 0.615 | [0.470, 0.670] | 0.616 | [0.441, 0.687] | 0.648 | 0.752 | 1011/1107/671/2039 |
| elapsed_time_norm_loto | 0.637 | [0.601, 0.730] | 0.705 | [0.657, 0.765] | 0.828 | 0.372 | 1909/209/1701/1009 |
| phase_lookup | 0.616 | [0.548, 0.778] | 0.704 | [0.618, 0.867] | 0.634 | 0.884 | 735/1383/314/2396 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 2118/0/2710/0 |
| v2_selected_open_only | 0.655 | [0.590, 0.714] | 0.949 | [0.895, 0.984] | 0.651 | 0.986 | 685/1433/39/2671 |

### open / test_episode / crop_clipped: n=3692 (pos 1651 / neg 2041), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.628 | - | 0.909 | - | 0.521 | 0.999 | 523/1518/2/1649 |
| zeroshot_pair_loto | 0.559 | - | 0.577 | - | 0.491 | 0.740 | 772/1269/429/1222 |
| zeroshot_sigmoid_loto | 0.614 | - | 0.634 | - | 0.553 | 0.658 | 1162/879/565/1086 |
| elapsed_time_norm_loto | 0.618 | - | 0.684 | - | 0.683 | 0.377 | 1752/289/1028/623 |
| phase_lookup | 0.623 | - | 0.704 | - | 0.525 | 0.912 | 682/1359/146/1505 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 2041/0/1651/0 |
| v2_selected_open_only | 0.682 | - | 0.948 | - | 0.561 | 0.993 | 758/1283/12/1639 |

### open / test_episode / hard_near_threshold: n=57 (pos 25 / neg 32), episodes=5

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.500 | - | 0.632 | - | 0.439 | 1.000 | 0/32/0/25 |
| zeroshot_pair_loto | 0.414 | - | 0.359 | - | 0.346 | 0.360 | 15/17/16/9 |
| zeroshot_sigmoid_loto | 0.494 | - | 0.584 | - | 0.435 | 0.800 | 6/26/5/20 |
| elapsed_time_norm_loto | 0.504 | - | 0.489 | - | 0.500 | 0.040 | 31/1/24/1 |
| phase_lookup | 0.500 | - | 0.497 | - | 0.439 | 1.000 | 0/32/0/25 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 32/0/25/0 |
| v2_selected_open_only | 0.500 | - | 0.458 | - | 0.439 | 1.000 | 0/32/0/25 |

## toggled_on / test_episode

episodes=3, tasks=installing_a_modem, thawing_frozen_food, turning_on_radio


### toggled_on / test_episode / all_labeled: n=1265 (pos 193 / neg 1072), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.705 | [0.558, 0.755] | 0.817 | [0.611, 0.832] | 0.237 | 0.974 | 467/605/5/188 |
| zeroshot_sigmoid_loto | 0.462 | [0.450, 0.500] | 0.326 | [0.293, 0.472] | 0.050 | 0.031 | 957/115/187/6 |
| elapsed_time_norm_loto | 0.744 | [0.717, 0.847] | 0.853 | [0.832, 0.972] | 0.337 | 0.756 | 785/287/47/146 |
| phase_lookup | 0.879 | [0.808, 0.943] | 0.913 | [0.805, 0.974] | 0.555 | 0.886 | 935/137/22/171 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 1072/0/193/0 |

### toggled_on / test_episode / train_filter: n=1265 (pos 193 / neg 1072), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.705 | - | 0.817 | - | 0.237 | 0.974 | 467/605/5/188 |
| zeroshot_sigmoid_loto | 0.462 | - | 0.326 | - | 0.050 | 0.031 | 957/115/187/6 |
| elapsed_time_norm_loto | 0.744 | - | 0.853 | - | 0.337 | 0.756 | 785/287/47/146 |
| phase_lookup | 0.879 | - | 0.913 | - | 0.555 | 0.886 | 935/137/22/171 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 1072/0/193/0 |

### toggled_on / test_episode / clean: n=863 (pos 159 / neg 704), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.611 | [0.512, 0.643] | 0.763 | [0.487, 0.764] | 0.227 | 0.969 | 179/525/5/154 |
| zeroshot_sigmoid_loto | 0.446 | [0.421, 0.500] | 0.294 | [0.233, 0.437] | 0.055 | 0.038 | 601/103/153/6 |
| elapsed_time_norm_loto | 0.671 | [0.635, 0.785] | 0.771 | [0.726, 0.965] | 0.298 | 0.730 | 431/273/43/116 |
| phase_lookup | 0.848 | [0.764, 0.911] | 0.876 | [0.756, 0.965] | 0.511 | 0.887 | 569/135/18/141 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 704/0/159/0 |

### toggled_on / test_episode / target: n=1265 (pos 193 / neg 1072), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.705 | [0.558, 0.755] | 0.817 | [0.611, 0.832] | 0.237 | 0.974 | 467/605/5/188 |
| zeroshot_sigmoid_loto | 0.462 | [0.450, 0.500] | 0.326 | [0.293, 0.472] | 0.050 | 0.031 | 957/115/187/6 |
| elapsed_time_norm_loto | 0.744 | [0.717, 0.847] | 0.853 | [0.832, 0.972] | 0.337 | 0.756 | 785/287/47/146 |
| phase_lookup | 0.879 | [0.808, 0.943] | 0.913 | [0.805, 0.974] | 0.555 | 0.886 | 935/137/22/171 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | – | 0.000 | 1072/0/193/0 |

### toggled_on / test_episode / crop_clipped: n=377 (pos 12 / neg 365), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---|
| m2_selected | 0.895 | - | 0.971 | - | 0.135 | 1.000 | 288/77/0/12 |
| zeroshot_sigmoid_loto | 0.484 | - | 0.345 | - | 0.000 | 0.000 | 353/12/12/0 |
| elapsed_time_norm_loto | 0.984 | - | 1.000 | - | 0.500 | 1.000 | 353/12/0/12 |
| phase_lookup | 1.000 | - | 1.000 | - | 1.000 | 1.000 | 365/0/0/12 |
| majority | 0.500 | - | 0.500 | - | – | 0.000 | 365/0/12/0 |
