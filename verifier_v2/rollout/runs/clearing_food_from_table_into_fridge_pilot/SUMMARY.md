# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/clearing_food_from_table_into_fridge_pilot

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| clearing_food_from_table_into_fridge_301_0 | True | 19603 | 19608 | False | 0.0 | 93.3 | 0.304 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**clearing_food_from_table_into_fridge_301_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tupperware.n.01_1,electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tupperware.n.01_2,electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__chicken.n.01_1,tupperware.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__chicken.n.01_1,tupperware.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple_pie.n.01_1,tupperware.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple_pie.n.01_1,tupperware.n.01_2)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
