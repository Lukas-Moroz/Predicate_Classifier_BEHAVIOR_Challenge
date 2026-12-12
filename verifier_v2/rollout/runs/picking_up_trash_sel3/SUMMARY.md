# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel3

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_310_0 | True | 7902 | 7905 | False | 0.6666666666666666 | 39.6 | 0.113 | ok |
| picking_up_trash_311_0 | True | 7902 | 7905 | False | 0.0 | 41.1 | 0.224 | ok |
| picking_up_trash_312_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 35.2 | 0.071 | ok |
| picking_up_trash_313_0 | True | 7902 | 7905 | False | 0.0 | 36.3 | 0.074 | ok |
| picking_up_trash_314_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 34.9 | 0.072 | ok |
| picking_up_trash_315_0 | True | 7902 | 7905 | False | 0.0 | 35.7 | 0.069 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_310_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=3759 changes=1 final=1 [[3759, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=4989 changes=1 final=1 [[4989, 0, 1]]

**picking_up_trash_311_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_312_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=4406 changes=1 final=1 [[4406, 0, 1]]

**picking_up_trash_313_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_314_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=7164 changes=1 final=1 [[7164, 0, 1]]

**picking_up_trash_315_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 2 ['picking_up_trash_312_0.partial-20261201T081429', 'picking_up_trash_313_0.partial-20261202T024047']
