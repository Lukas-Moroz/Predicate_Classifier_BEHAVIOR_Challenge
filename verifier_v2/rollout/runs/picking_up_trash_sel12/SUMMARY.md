# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel12

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_316_0 | True | 7902 | 7905 | False | 0.6666666666666666 | 35.5 | 0.091 | ok |
| picking_up_trash_317_0 | True | 7902 | 7905 | False | 0.0 | 35.6 | 0.058 | ok |
| picking_up_trash_318_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 36.3 | 0.081 | ok |
| picking_up_trash_319_0 | True | 7902 | 7905 | False | 0.0 | 35.6 | 0.075 | ok |
| picking_up_trash_320_0 | True | 7902 | 7905 | False | 0.0 | 39.1 | 0.151 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_316_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=5376 changes=1 final=1 [[5376, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=6871 changes=1 final=1 [[6871, 0, 1]]

**picking_up_trash_317_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_318_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=5673 changes=1 final=1 [[5673, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_319_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_320_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
