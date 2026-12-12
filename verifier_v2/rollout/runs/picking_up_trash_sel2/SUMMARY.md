# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel2

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_trash_302_0 | True | 7902 | 7905 | False | 0.0 | 38.9 | 0.063 | ok |
| picking_up_trash_303_0 | False | None | None | None | None | None | None | ok |
| picking_up_trash_305_0 | True | 7902 | 7905 | False | 0.0 | 36.4 | 0.239 | ok |
| picking_up_trash_306_0 | True | 7902 | 7905 | False | 0.3333333333333333 | 40.8 | 0.08 | ok |
| picking_up_trash_307_0 | True | 7902 | 7905 | False | 0.0 | 39.8 | 0.182 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_trash_302_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_303_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=None []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=None []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=None []

**picking_up_trash_305_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_306_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=7804 changes=1 final=1 [[7804, 0, 1]]
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_trash_307_0**
- `inside(can__of__soda.n.01_1,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_2,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(can__of__soda.n.01_3,ashcan.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 11 ['picking_up_trash_302_0.partial-20261201T041246', 'picking_up_trash_302_0.partial-20261201T042607', 'picking_up_trash_303_0.partial-20261201T044331', 'picking_up_trash_303_0.partial-20261201T044638', 'picking_up_trash_303_0.partial-20261201T045913', 'picking_up_trash_305_0.partial-20261201T050644', 'picking_up_trash_305_0.partial-20261201T050655', 'picking_up_trash_306_0.partial-20261201T054313', 'picking_up_trash_306_0.partial-20261201T054717', 'picking_up_trash_307_0.partial-20261201T060708', 'picking_up_trash_307_0.partial-20261201T063153']
