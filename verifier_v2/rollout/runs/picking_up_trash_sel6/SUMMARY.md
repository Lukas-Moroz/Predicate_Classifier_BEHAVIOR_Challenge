# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel6

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_306_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 37.3 | 0.057 | ok |
| picking_up_trash_307_0 | True | 7902 | 7905 | False | 0.0 | 35.2 | 0.173 | ok |
| picking_up_trash_308_0 | True | 7902 | 7905 | False | 0.0 | 36.0 | 0.05 | ok |
| picking_up_trash_309_0 | True | 6002 | 6006 | True | 1.0 | 27.6 | 0.05 | ok |
| picking_up_trash_310_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 35.8 | 0.085 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_306_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=6387 changes=1 final=1 [[6387, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_307_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_308_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_309_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=6002 changes=1 final=1 [[6002, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=3363 changes=1 final=1 [[3363, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=2774 changes=1 final=1 [[2774, 0, 1]]

**picking_up_trash_310_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=7441 changes=1 final=1 [[7441, 0, 1]]
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
