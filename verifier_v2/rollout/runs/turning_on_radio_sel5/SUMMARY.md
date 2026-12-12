# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/turning_on_radio_sel5

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| turning_on_radio_301_0 | True | 3225 | 3228 | False | 0.0 | 14.2 | 0.022 | ok |
| turning_on_radio_302_0 | True | 3225 | 3228 | False | 0.0 | 14.0 | 0.019 | ok |
| turning_on_radio_303_0 | True | 1255 | 1260 | True | 1.0 | 5.3 | 0.019 | ok |
| turning_on_radio_304_0 | True | 3225 | 3228 | False | 0.0 | 13.9 | 0.019 | ok |
| turning_on_radio_305_0 | True | 3225 | 3228 | False | 0.0 | 14.1 | 0.026 | ok |
| turning_on_radio_306_0 | True | 1484 | 1488 | True | 1.0 | 6.5 | 0.025 | ok |
| turning_on_radio_307_0 | True | 3225 | 3228 | False | 0.0 | 14.0 | 0.024 | ok |
| turning_on_radio_308_0 | True | 3225 | 3228 | False | 0.0 | 14.3 | 0.026 | ok |
| turning_on_radio_309_0 | True | 1346 | 1350 | True | 1.0 | 5.9 | 0.026 | ok |
| turning_on_radio_310_0 | True | 1060 | 1065 | True | 1.0 | 4.7 | 0.024 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**turning_on_radio_301_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_302_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_303_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1255 changes=1 final=1 [[1255, 0, 1]]

**turning_on_radio_304_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_305_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_306_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1484 changes=1 final=1 [[1484, 0, 1]]

**turning_on_radio_307_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_308_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_309_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1346 changes=1 final=1 [[1346, 0, 1]]

**turning_on_radio_310_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1060 changes=1 final=1 [[1060, 0, 1]]

Partial/superseded attempts kept aside: 2 ['turning_on_radio_302_0.partial-20261201T081446', 'turning_on_radio_305_0.partial-20261202T023338']
