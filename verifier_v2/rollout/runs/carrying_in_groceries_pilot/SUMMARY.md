# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/carrying_in_groceries_pilot

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| carrying_in_groceries_301_0 | True | 21413 | 21417 | False | 0.0 | 66.4 | 0.126 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**carrying_in_groceries_301_0**
- `open(car.n.01_1)` [ok] first_true=1 changes=0 final=1 []
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(beefsteak_tomato.n.01_1,electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(carton__of__milk.n.01_1,electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
