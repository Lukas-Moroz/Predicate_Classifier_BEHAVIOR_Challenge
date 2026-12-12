# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/turning_on_radio_sel4

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| turning_on_radio_311_0 | True | 3225 | 3228 | False | 0.0 | 15.1 | 0.021 | ok |
| turning_on_radio_312_0 | True | 3225 | 3228 | False | 0.0 | 14.2 | 0.019 | ok |
| turning_on_radio_313_0 | True | 3225 | 3228 | False | 0.0 | 13.9 | 0.022 | ok |
| turning_on_radio_314_0 | True | 3225 | 3228 | False | 0.0 | 13.8 | 0.021 | ok |
| turning_on_radio_315_0 | True | 3225 | 3228 | False | 0.0 | 15.5 | 0.016 | ok |
| turning_on_radio_316_0 | True | 3225 | 3228 | False | 0.0 | 17.8 | 0.016 | ok |
| turning_on_radio_317_0 | True | 1612 | 1617 | True | 1.0 | 6.8 | 0.022 | ok |
| turning_on_radio_318_0 | True | 3225 | 3228 | False | 0.0 | 13.9 | 0.023 | ok |
| turning_on_radio_319_0 | True | 1564 | 1569 | True | 1.0 | 6.7 | 0.025 | ok |
| turning_on_radio_320_0 | True | 3225 | 3228 | False | 0.0 | 13.6 | 0.023 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**turning_on_radio_311_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_312_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_313_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_314_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_315_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_316_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_317_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1612 changes=1 final=1 [[1612, 0, 1]]

**turning_on_radio_318_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_319_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1564 changes=1 final=1 [[1564, 0, 1]]

**turning_on_radio_320_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 4 ['turning_on_radio_313_0.partial-20261201T071516', 'turning_on_radio_313_0.partial-20261202T023246', 'turning_on_radio_314_0.partial-20261202T025015', 'turning_on_radio_316_0.partial-20261201T084529']
