# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/turning_on_radio_sel1

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| turning_on_radio_305_0 | True | 3225 | 3228 | False | 0.0 | 14.1 | 0.021 | ok |
| turning_on_radio_306_0 | True | 1445 | 1449 | True | 1.0 | 6.3 | 0.02 | ok |
| turning_on_radio_308_0 | True | 1157 | 1161 | True | 1.0 | 5.6 | 0.018 | ok |
| turning_on_radio_310_0 | True | 1171 | 1176 | True | 1.0 | 5.2 | 0.021 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**turning_on_radio_305_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_306_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1445 changes=1 final=1 [[1445, 0, 1]]

**turning_on_radio_308_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1157 changes=1 final=1 [[1157, 0, 1]]

**turning_on_radio_310_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1171 changes=1 final=1 [[1171, 0, 1]]

Partial/superseded attempts kept aside: 0 []
