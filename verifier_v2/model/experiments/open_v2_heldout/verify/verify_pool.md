# PLUMBING CHECK on pool tasks 2/25/64 (in-sample, NOT a result)

Model `C_mlp256_do0.5_wd0.01_ep20` refit on the open_v2 pool; thresholds fixed in PROTOCOL.md.


## pool_check_in_sample

| task | scene | n (pos) | eps | model bacc (primary) | model bacc (strict) | model AUROC | elapsed bacc (primary) | elapsed bacc (strict) | elapsed AUROC |
|---|---|---|---|---|---|---|---|---|---|
| 2 putting_away_Halloween_decorations | house_double_floor_lower | 12692 (4999) | 7 | 0.988 | 0.988 | 1.000 | 0.618 | 0.618 | 0.668 |
| 25 clearing_food_from_table_into_fridge | house_double_floor_lower | 14150 (2788) | 7 | 0.996 | 0.996 | 1.000 | 0.477 | 0.477 | 0.567 |
| 64 setting_the_table | house_single_floor | 14658 (1399) | 5 | 0.994 | 0.994 | 1.000 | 0.676 | 0.676 | 0.551 |
| POOLED  |  | 41500 (9186) | 19 | 0.993 | 0.993 | 1.000 | 0.562 | 0.562 | 0.601 |

Pooled model bootstrap 95% CI (episode-level): bacc [0.990621940851216, 0.9945552497294231], AUROC [0.9997775718703886, 0.9999269713971303]


## Pre-registered verdict (new-scene tasks 82/83/86; gap >= 0.05 and ahead on >= ceil(0.8 x tasks))

```json
{
 "mean_task_bacc_model": 0.9927466115255986,
 "mean_task_bacc_elapsed": 0.5906838992413431,
 "gap": 0.4020627122842555,
 "ahead": 3,
 "tasks": 3,
 "need": 3,
 "verified": true
}
```

