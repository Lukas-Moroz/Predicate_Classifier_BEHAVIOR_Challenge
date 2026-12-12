# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel11

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_311_0 | True | 7902 | 7905 | False | 0.0 | 35.9 | 0.227 | ok |
| picking_up_trash_312_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 35.2 | 0.099 | ok |
| picking_up_trash_313_0 | True | 7902 | 7905 | False | 0.0 | 36.0 | 0.076 | ok |
| picking_up_trash_314_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 35.8 | 0.083 | ok |
| picking_up_trash_315_0 | True | 7902 | 7905 | False | 0.0 | 36.3 | 0.084 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_311_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_312_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=6803 changes=1 final=1 [[6803, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_313_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_314_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=4018 changes=1 final=1 [[4018, 0, 1]]

**picking_up_trash_315_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
