# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/rearranging_kitchen_furniture_pilot

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| rearranging_kitchen_furniture_301_0 | True | 13415 | 13419 | False | 0.0 | 42.2 | 0.275 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**rearranging_kitchen_furniture_301_0**
- `open(cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `open(cabinet.n.01_2)` [ok] first_true=9470 changes=1 final=1 [[9470, 0, 1]]
- `inside(toaster.n.02_1,cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(toaster.n.02_1,cabinet.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(food_processor.n.01_1,cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(food_processor.n.01_1,cabinet.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(french_press.n.01_1,cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(french_press.n.01_1,cabinet.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `toggled_on(food_processor.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `toggled_on(toaster.n.02_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
