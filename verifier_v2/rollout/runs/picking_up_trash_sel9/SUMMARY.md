# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel9

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_301_0 | True | 7902 | 7905 | False | 0.0 | 34.8 | 0.055 | ok |
| picking_up_trash_302_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 36.0 | 0.055 | ok |
| picking_up_trash_303_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 35.7 | 0.1 | ok |
| picking_up_trash_304_0 | True | 7902 | 7905 | False | 0.0 | 35.0 | 0.047 | ok |
| picking_up_trash_305_0 | True | 7902 | 7905 | False | 0.0 | 35.5 | 0.182 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_301_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_302_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=2591 changes=1 final=1 [[2591, 0, 1]]

**picking_up_trash_303_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=5256 changes=1 final=1 [[5256, 0, 1]]

**picking_up_trash_304_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_305_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
