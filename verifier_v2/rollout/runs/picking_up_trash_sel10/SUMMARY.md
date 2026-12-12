# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel10

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_306_0 | True | 7902 | 7905 | False | 0.6666666666666666 | 36.2 | 0.066 | ok |
| picking_up_trash_307_0 | True | 7902 | 7905 | False | 0.0 | 35.8 | 0.101 | ok |
| picking_up_trash_308_0 | True | 7902 | 7905 | False | 0.6666666666666666 | 35.7 | 0.059 | ok |
| picking_up_trash_309_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 34.9 | 0.048 | ok |
| picking_up_trash_310_0 | True | 7902 | 7905 | False | 0.0 | 35.4 | 0.088 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_306_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=5760 changes=1 final=1 [[5760, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=4435 changes=1 final=1 [[4435, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_307_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_308_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=5670 changes=1 final=1 [[5670, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=4350 changes=1 final=1 [[4350, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_309_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=2207 changes=1 final=1 [[2207, 0, 1]]

**picking_up_trash_310_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
