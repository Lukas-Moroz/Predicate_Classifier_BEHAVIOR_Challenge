# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel8

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_316_0 | True | 7902 | 7905 | False | 0.0 | 35.6 | 0.18 | ok |
| picking_up_trash_317_0 | True | 7902 | 7905 | False | 0.6666666666666666 | 36.8 | 0.057 | ok |
| picking_up_trash_318_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 37.2 | 0.064 | ok |
| picking_up_trash_319_0 | True | 7902 | 7905 | False | 0.0 | 35.9 | 0.18 | ok |
| picking_up_trash_320_0 | True | 7902 | 7905 | False | 0.0 | 36.1 | 0.081 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_316_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_317_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=2794 changes=1 final=1 [[2794, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=5512 changes=1 final=1 [[5512, 0, 1]]

**picking_up_trash_318_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=5526 changes=1 final=1 [[5526, 0, 1]]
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
