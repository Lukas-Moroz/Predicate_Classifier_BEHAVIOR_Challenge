# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/can_meat_pilot

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| can_meat_301_0 | True | 17771 | 17775 | False | 0.0 | 43.9 | 0.373 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**can_meat_301_0**
- `open(hinged_jar.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `open(hinged_jar.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `open(cabinet.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(hinged_jar.n.01_1,cabinet.n.01_1)` [ok] first_true=1 changes=0 final=1 []
- `inside(hinged_jar.n.01_2,cabinet.n.01_1)` [ok] first_true=1 changes=0 final=1 []
- `inside(bratwurst.n.01_1,hinged_jar.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_1,hinged_jar.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_2,hinged_jar.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_2,hinged_jar.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_3,hinged_jar.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_3,hinged_jar.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_4,hinged_jar.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bratwurst.n.01_4,hinged_jar.n.01_2)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
