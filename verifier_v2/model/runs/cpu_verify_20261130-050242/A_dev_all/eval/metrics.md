# verifier_v2 evaluation

samples: `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/dev_samples.parquet` (sha256 `bc52f9f10431`)  
run: `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/runs/cpu_verify_20261130-050242/A_dev_all/train`

Thresholds: heads 0.5 (class-weighted BCE); zero-shot calibrated on val; baselines fit on train target rows and applied to all rows (they cannot tell objects in one frame apart). Baselines use only t_seconds / phase_name. CI = episode-level bootstrap 95% percentile. **Main number: slice `target`** (all distractors are closed); cleanest perception test: `same_model_heldout`.

Note: no sidecar at /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/samples_extra.parquet: every row treated as role=target


## val

episodes=1, tasks=rearranging_kitchen_furniture; label -1 excluded: 22; phase names seen in train: 100.0%


### val / all_labeled: n=44 (pos 22 / neg 22), episodes=1

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.750 | – | 0.787 | – | 1.000 | 0.500 | 0.667 | 22/0/11/11 |
| linear | 0.705 | – | 0.798 | – | 0.667 | 0.818 | 0.735 | 13/9/4/18 |
| zeroshot_pair | 0.682 | – | 0.663 | – | 0.611 | 1.000 | 0.759 | 8/14/0/22 |
| zeroshot_sigmoid | 0.568 | – | 0.500 | – | 0.571 | 0.545 | 0.558 | 13/9/10/12 |
| majority | 0.500 | – | 0.500 | – | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.727 | – | 0.711 | – | 0.647 | 1.000 | 0.786 | 10/12/0/22 |
| elapsed_time_norm | 0.795 | – | 0.944 | – | 0.710 | 1.000 | 0.830 | 13/9/0/22 |
| phase_lookup | 0.523 | – | 0.572 | – | 0.524 | 0.500 | 0.512 | 12/10/11/11 |

Per task (balanced accuracy / AUROC):

| method | rearranging_kitchen_furniture |
|---|---|
| mlp | 0.750 / 0.787 |
| linear | 0.705 / 0.798 |
| zeroshot_pair | 0.682 / 0.663 |
| zeroshot_sigmoid | 0.568 / 0.500 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.727 / 0.711 |
| elapsed_time_norm | 0.795 / 0.944 |
| phase_lookup | 0.523 / 0.572 |

Per object category (balanced accuracy / AUROC):

| method | cabinet |
|---|---|
| mlp | 0.750 / 0.787 |
| linear | 0.705 / 0.798 |
| zeroshot_pair | 0.682 / 0.663 |
| zeroshot_sigmoid | 0.568 / 0.500 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.727 / 0.711 |
| elapsed_time_norm | 0.795 / 0.944 |
| phase_lookup | 0.523 / 0.572 |

### val / train_filter: n=44 (pos 22 / neg 22), episodes=1

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.750 | – | 0.787 | – | 1.000 | 0.500 | 0.667 | 22/0/11/11 |
| linear | 0.705 | – | 0.798 | – | 0.667 | 0.818 | 0.735 | 13/9/4/18 |
| zeroshot_pair | 0.682 | – | 0.663 | – | 0.611 | 1.000 | 0.759 | 8/14/0/22 |
| zeroshot_sigmoid | 0.568 | – | 0.500 | – | 0.571 | 0.545 | 0.558 | 13/9/10/12 |
| majority | 0.500 | – | 0.500 | – | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.727 | – | 0.711 | – | 0.647 | 1.000 | 0.786 | 10/12/0/22 |
| elapsed_time_norm | 0.795 | – | 0.944 | – | 0.710 | 1.000 | 0.830 | 13/9/0/22 |
| phase_lookup | 0.523 | – | 0.572 | – | 0.524 | 0.500 | 0.512 | 12/10/11/11 |

### val / clean: n=44 (pos 22 / neg 22), episodes=1

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.750 | – | 0.787 | – | 1.000 | 0.500 | 0.667 | 22/0/11/11 |
| linear | 0.705 | – | 0.798 | – | 0.667 | 0.818 | 0.735 | 13/9/4/18 |
| zeroshot_pair | 0.682 | – | 0.663 | – | 0.611 | 1.000 | 0.759 | 8/14/0/22 |
| zeroshot_sigmoid | 0.568 | – | 0.500 | – | 0.571 | 0.545 | 0.558 | 13/9/10/12 |
| majority | 0.500 | – | 0.500 | – | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.727 | – | 0.711 | – | 0.647 | 1.000 | 0.786 | 10/12/0/22 |
| elapsed_time_norm | 0.795 | – | 0.944 | – | 0.710 | 1.000 | 0.830 | 13/9/0/22 |
| phase_lookup | 0.523 | – | 0.572 | – | 0.524 | 0.500 | 0.512 | 12/10/11/11 |

### val / target: n=44 (pos 22 / neg 22), episodes=1

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.750 | – | 0.787 | – | 1.000 | 0.500 | 0.667 | 22/0/11/11 |
| linear | 0.705 | – | 0.798 | – | 0.667 | 0.818 | 0.735 | 13/9/4/18 |
| zeroshot_pair | 0.682 | – | 0.663 | – | 0.611 | 1.000 | 0.759 | 8/14/0/22 |
| zeroshot_sigmoid | 0.568 | – | 0.500 | – | 0.571 | 0.545 | 0.558 | 13/9/10/12 |
| majority | 0.500 | – | 0.500 | – | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.727 | – | 0.711 | – | 0.647 | 1.000 | 0.786 | 10/12/0/22 |
| elapsed_time_norm | 0.795 | – | 0.944 | – | 0.710 | 1.000 | 0.830 | 13/9/0/22 |
| phase_lookup | 0.523 | – | 0.572 | – | 0.524 | 0.500 | 0.512 | 12/10/11/11 |

Per task (balanced accuracy / AUROC):

| method | rearranging_kitchen_furniture |
|---|---|
| mlp | 0.750 / 0.787 |
| linear | 0.705 / 0.798 |
| zeroshot_pair | 0.682 / 0.663 |
| zeroshot_sigmoid | 0.568 / 0.500 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.727 / 0.711 |
| elapsed_time_norm | 0.795 / 0.944 |
| phase_lookup | 0.523 / 0.572 |

Per object category (balanced accuracy / AUROC):

| method | cabinet |
|---|---|
| mlp | 0.750 / 0.787 |
| linear | 0.705 / 0.798 |
| zeroshot_pair | 0.682 / 0.663 |
| zeroshot_sigmoid | 0.568 / 0.500 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.727 / 0.711 |
| elapsed_time_norm | 0.795 / 0.944 |
| phase_lookup | 0.523 / 0.572 |

## test_episode

episodes=3, tasks=rearranging_kitchen_furniture; label -1 excluded: 22; phase names seen in train: 95.5%


### test_episode / all_labeled: n=44 (pos 22 / neg 22), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.818 | [0.714, 0.944] | 0.915 | [0.768, 0.952] | 1.000 | 0.636 | 0.778 | 22/0/8/14 |
| linear | 0.591 | [0.545, 0.667] | 0.576 | [0.567, 0.607] | 0.591 | 0.591 | 0.591 | 13/9/9/13 |
| zeroshot_pair | 0.659 | [0.625, 0.688] | 0.804 | [0.694, 0.917] | 0.595 | 1.000 | 0.746 | 7/15/0/22 |
| zeroshot_sigmoid | 0.659 | [0.583, 0.723] | 0.659 | [0.583, 0.732] | 0.684 | 0.591 | 0.634 | 16/6/9/13 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.818 | [0.625, 0.938] | 0.913 | [0.839, 0.931] | 0.733 | 1.000 | 0.846 | 14/8/0/22 |
| elapsed_time_norm | 0.886 | [0.688, 1.000] | 0.979 | [0.955, 1.000] | 0.815 | 1.000 | 0.898 | 17/5/0/22 |
| phase_lookup | 0.591 | [0.500, 0.646] | 0.715 | [0.625, 0.826] | 0.600 | 0.545 | 0.571 | 14/8/10/12 |

Per task (balanced accuracy / AUROC):

| method | rearranging_kitchen_furniture |
|---|---|
| mlp | 0.818 / 0.915 |
| linear | 0.591 / 0.576 |
| zeroshot_pair | 0.659 / 0.804 |
| zeroshot_sigmoid | 0.659 / 0.659 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.818 / 0.913 |
| elapsed_time_norm | 0.886 / 0.979 |
| phase_lookup | 0.591 / 0.715 |

Per object category (balanced accuracy / AUROC):

| method | cabinet |
|---|---|
| mlp | 0.818 / 0.915 |
| linear | 0.591 / 0.576 |
| zeroshot_pair | 0.659 / 0.804 |
| zeroshot_sigmoid | 0.659 / 0.659 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.818 / 0.913 |
| elapsed_time_norm | 0.886 / 0.979 |
| phase_lookup | 0.591 / 0.715 |

### test_episode / train_filter: n=44 (pos 22 / neg 22), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.818 | – | 0.915 | – | 1.000 | 0.636 | 0.778 | 22/0/8/14 |
| linear | 0.591 | – | 0.576 | – | 0.591 | 0.591 | 0.591 | 13/9/9/13 |
| zeroshot_pair | 0.659 | – | 0.804 | – | 0.595 | 1.000 | 0.746 | 7/15/0/22 |
| zeroshot_sigmoid | 0.659 | – | 0.659 | – | 0.684 | 0.591 | 0.634 | 16/6/9/13 |
| majority | 0.500 | – | 0.500 | – | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.818 | – | 0.913 | – | 0.733 | 1.000 | 0.846 | 14/8/0/22 |
| elapsed_time_norm | 0.886 | – | 0.979 | – | 0.815 | 1.000 | 0.898 | 17/5/0/22 |
| phase_lookup | 0.591 | – | 0.715 | – | 0.600 | 0.545 | 0.571 | 14/8/10/12 |

### test_episode / clean: n=44 (pos 22 / neg 22), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.818 | [0.714, 0.944] | 0.915 | [0.768, 0.952] | 1.000 | 0.636 | 0.778 | 22/0/8/14 |
| linear | 0.591 | [0.545, 0.667] | 0.576 | [0.567, 0.607] | 0.591 | 0.591 | 0.591 | 13/9/9/13 |
| zeroshot_pair | 0.659 | [0.625, 0.688] | 0.804 | [0.694, 0.917] | 0.595 | 1.000 | 0.746 | 7/15/0/22 |
| zeroshot_sigmoid | 0.659 | [0.583, 0.723] | 0.659 | [0.583, 0.732] | 0.684 | 0.591 | 0.634 | 16/6/9/13 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.818 | [0.625, 0.938] | 0.913 | [0.839, 0.931] | 0.733 | 1.000 | 0.846 | 14/8/0/22 |
| elapsed_time_norm | 0.886 | [0.688, 1.000] | 0.979 | [0.955, 1.000] | 0.815 | 1.000 | 0.898 | 17/5/0/22 |
| phase_lookup | 0.591 | [0.500, 0.646] | 0.715 | [0.625, 0.826] | 0.600 | 0.545 | 0.571 | 14/8/10/12 |

### test_episode / target: n=44 (pos 22 / neg 22), episodes=3

| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |
|---|---:|---|---:|---|---:|---:|---:|---|
| mlp | 0.818 | [0.714, 0.944] | 0.915 | [0.768, 0.952] | 1.000 | 0.636 | 0.778 | 22/0/8/14 |
| linear | 0.591 | [0.545, 0.667] | 0.576 | [0.567, 0.607] | 0.591 | 0.591 | 0.591 | 13/9/9/13 |
| zeroshot_pair | 0.659 | [0.625, 0.688] | 0.804 | [0.694, 0.917] | 0.595 | 1.000 | 0.746 | 7/15/0/22 |
| zeroshot_sigmoid | 0.659 | [0.583, 0.723] | 0.659 | [0.583, 0.732] | 0.684 | 0.591 | 0.634 | 16/6/9/13 |
| majority | 0.500 | [0.500, 0.500] | 0.500 | [0.500, 0.500] | 0.500 | 1.000 | 0.667 | 0/22/0/22 |
| elapsed_time | 0.818 | [0.625, 0.938] | 0.913 | [0.839, 0.931] | 0.733 | 1.000 | 0.846 | 14/8/0/22 |
| elapsed_time_norm | 0.886 | [0.688, 1.000] | 0.979 | [0.955, 1.000] | 0.815 | 1.000 | 0.898 | 17/5/0/22 |
| phase_lookup | 0.591 | [0.500, 0.646] | 0.715 | [0.625, 0.826] | 0.600 | 0.545 | 0.571 | 14/8/10/12 |

Per task (balanced accuracy / AUROC):

| method | rearranging_kitchen_furniture |
|---|---|
| mlp | 0.818 / 0.915 |
| linear | 0.591 / 0.576 |
| zeroshot_pair | 0.659 / 0.804 |
| zeroshot_sigmoid | 0.659 / 0.659 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.818 / 0.913 |
| elapsed_time_norm | 0.886 / 0.979 |
| phase_lookup | 0.591 / 0.715 |

Per object category (balanced accuracy / AUROC):

| method | cabinet |
|---|---|
| mlp | 0.818 / 0.915 |
| linear | 0.591 / 0.576 |
| zeroshot_pair | 0.659 / 0.804 |
| zeroshot_sigmoid | 0.659 / 0.659 |
| majority | 0.500 / 0.500 |
| elapsed_time | 0.818 / 0.913 |
| elapsed_time_norm | 0.886 / 0.979 |
| phase_lookup | 0.591 / 0.715 |

## test_heldout_task

no labelled rows in this split


Notes: balanced accuracy is undefined (–) on single-class slices (e.g. distractor-only). phase_lookup falls back to the train prior for phase names never seen in train, so on test_heldout_task it degrades toward majority where the held-out task's phase names differ. elapsed_time_norm divides by the evaluated episode's own maximum t_seconds.

