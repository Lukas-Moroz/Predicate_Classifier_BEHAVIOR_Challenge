# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/turning_on_radio_sel2

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| turning_on_radio_305_0 | True | 3225 | 3228 | False | 0.0 | 13.9 | 0.02 | ok |
| turning_on_radio_306_0 | True | 1641 | 1644 | True | 1.0 | 7.1 | 0.021 | ok |
| turning_on_radio_308_0 | True | 1870 | 1875 | True | 1.0 | 8.4 | 0.022 | ok |
| turning_on_radio_310_0 | True | 3225 | 3228 | False | 0.0 | 14.4 | 0.021 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**turning_on_radio_305_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_306_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1641 changes=1 final=1 [[1641, 0, 1]]

**turning_on_radio_308_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1870 changes=1 final=1 [[1870, 0, 1]]

**turning_on_radio_310_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
