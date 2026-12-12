# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/dryrun/out/run

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| boxing_food_after_dinner_301_0 | True | 60 | 63 | False | 0.25 | 0.1 | 0.189 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**boxing_food_after_dinner_301_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=20 changes=2 final=0 [[20, 0, 1], [45, 1, 0]]
- `open(cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tupperware.n.01_1,electric_refrigerator.n.01_1)` [ok] first_true=30 changes=1 final=1 [[30, 0, 1]]
- `inside(tupperware.n.01_1,cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(taco.n.02_1,tupperware.n.01_1)` [ok] first_true=None changes=0 final=None []
- `inside(taco.n.02_2,tupperware.n.01_1)` [missing_object] first_true=None changes=0 final=None []
- `ontop(plate.n.04_1,sink.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `ontop(plate.n.04_2,sink.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
