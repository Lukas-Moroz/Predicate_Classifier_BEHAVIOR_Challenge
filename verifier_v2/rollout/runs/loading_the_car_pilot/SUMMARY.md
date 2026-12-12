# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/loading_the_car_pilot

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| loading_the_car_301_0 | True | 28840 | 28845 | False | 0.0 | 87.3 | 0.604 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**loading_the_car_301_0**
- `open(car.n.01_1)` [ok] first_true=3674 changes=4 final=0 [[3674, 0, 1], [3675, 1, 0], [3677, 0, 1], [9649, 1, 0]]
- `inside(container.n.01_1,car.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(digital_camera.n.01_1,container.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_racket.n.01_1,car.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `toggled_on(digital_camera.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
