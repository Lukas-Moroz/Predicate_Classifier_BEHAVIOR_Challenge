# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/turning_on_radio_sel3

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| turning_on_radio_301_0 | True | 1125 | 1128 | True | 1.0 | 5.0 | 0.018 | ok |
| turning_on_radio_302_0 | True | 3225 | 3228 | False | 0.0 | 14.3 | 0.018 | ok |
| turning_on_radio_303_0 | True | 3225 | 3228 | False | 0.0 | 14.1 | 0.018 | ok |
| turning_on_radio_304_0 | True | 3225 | 3228 | False | 0.0 | 14.1 | 0.019 | ok |
| turning_on_radio_307_0 | True | 3225 | 3228 | False | 0.0 | 14.1 | 0.017 | ok |
| turning_on_radio_309_0 | True | 3225 | 3228 | False | 0.0 | 14.0 | 0.017 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**turning_on_radio_301_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=1125 changes=1 final=1 [[1125, 0, 1]]

**turning_on_radio_302_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_303_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_304_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_307_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

**turning_on_radio_309_0**
- `toggled_on(radio_receiver.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
