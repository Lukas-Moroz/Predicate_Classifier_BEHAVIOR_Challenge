# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/preparing_lunch_box_att2

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| preparing_lunch_box_301_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 50.6 | 0.194 | ok |
| preparing_lunch_box_302_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 50.9 | 0.236 | ok |
| preparing_lunch_box_303_0 | True | 12368 | 12372 | False | 0.0 | 32.1 | 0.255 | ok |
| preparing_lunch_box_304_0 | True | 12368 | 12372 | False | 0.0 | 56.5 | 0.233 | ok |
| preparing_lunch_box_305_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 60.0 | 0.238 | ok |
| preparing_lunch_box_306_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 63.6 | 0.197 | ok |
| preparing_lunch_box_307_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 50.2 | 0.185 | ok |
| preparing_lunch_box_308_0 | True | 12368 | 12372 | False | 0.5 | 51.4 | 0.205 | ok |
| preparing_lunch_box_309_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 50.1 | 0.248 | ok |
| preparing_lunch_box_310_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 50.7 | 0.225 | ok |
| preparing_lunch_box_311_0 | True | 12368 | 12372 | False | 0.6666666666666666 | 32.9 | 0.278 | ok |
| preparing_lunch_box_312_0 | True | 12368 | 12372 | False | 0.5 | 31.8 | 0.252 | ok |
| preparing_lunch_box_313_0 | True | 12368 | 12372 | False | 0.0 | 31.0 | 0.286 | ok |
| preparing_lunch_box_314_0 | True | 12368 | 12372 | False | 0.5 | 34.1 | 0.284 | ok |
| preparing_lunch_box_315_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 34.0 | 0.238 | ok |
| preparing_lunch_box_316_0 | True | 12368 | 12372 | False | 0.0 | 33.1 | 0.298 | ok |
| preparing_lunch_box_317_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 33.5 | 0.225 | ok |
| preparing_lunch_box_318_0 | True | 12368 | 12372 | False | 0.5 | 33.2 | 0.291 | ok |
| preparing_lunch_box_319_0 | True | 12368 | 12372 | False | 0.0 | 32.7 | 0.28 | ok |
| preparing_lunch_box_320_0 | True | 12368 | 12372 | False | 0.0 | 31.2 | 0.291 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**preparing_lunch_box_301_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=3868 changes=1 final=1 [[3868, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=6783 changes=1 final=1 [[6783, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_302_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=7469 changes=1 final=1 [[7469, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3691 changes=7 final=1 [[3691, 0, 1], [3692, 1, 0], [3693, 0, 1], [3694, 1, 0], [3695, 0, 1], [3696, 1, 0]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=6155 changes=3 final=1 [[6155, 0, 1], [6158, 1, 0], [6159, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_303_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_304_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=558 changes=2 final=0 [[558, 0, 1], [8462, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_305_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=892 changes=2 final=0 [[892, 0, 1], [5106, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=6393 changes=1 final=1 [[6393, 0, 1]]

**preparing_lunch_box_306_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3359 changes=1 final=1 [[3359, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=4921 changes=1 final=1 [[4921, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_307_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=11201 changes=1 final=1 [[11201, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=11978 changes=1 final=1 [[11978, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_308_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=854 changes=1 final=1 [[854, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=8643 changes=5 final=1 [[8643, 0, 1], [8645, 1, 0], [8646, 0, 1], [8661, 1, 0], [8675, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=8262 changes=3 final=1 [[8262, 0, 1], [8651, 1, 0], [8654, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=4148 changes=1 final=1 [[4148, 0, 1]]

**preparing_lunch_box_309_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=830 changes=2 final=0 [[830, 0, 1], [4065, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=5778 changes=1 final=1 [[5778, 0, 1]]

**preparing_lunch_box_310_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=7472 changes=1 final=1 [[7472, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4851 changes=3 final=1 [[4851, 0, 1], [4856, 1, 0], [4858, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=3668 changes=3 final=1 [[3668, 0, 1], [3670, 1, 0], [3671, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_311_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=11089 changes=3 final=1 [[11089, 0, 1], [11091, 1, 0], [11092, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=8608 changes=1 final=1 [[8608, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=8732 changes=1 final=1 [[8732, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4321 changes=5 final=1 [[4321, 0, 1], [4340, 1, 0], [4343, 0, 1], [4345, 1, 0], [4361, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=6170 changes=1 final=1 [[6170, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_312_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=9989 changes=1 final=1 [[9989, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=10594 changes=3 final=1 [[10594, 0, 1], [10595, 1, 0], [10597, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=6390 changes=1 final=1 [[6390, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_313_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=2458 changes=1 final=1 [[2458, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_314_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=7448 changes=2 final=0 [[7448, 0, 1], [10782, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=5938 changes=1 final=1 [[5938, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=6202 changes=1 final=1 [[6202, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4004 changes=1 final=1 [[4004, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_315_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4728 changes=1 final=1 [[4728, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_316_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=588 changes=10 final=0 [[588, 0, 1], [1190, 1, 0], [5979, 0, 1], [5986, 1, 0], [6132, 0, 1], [6200, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_317_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3459 changes=1 final=1 [[3459, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_318_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=7774 changes=1 final=1 [[7774, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=5337 changes=1 final=1 [[5337, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=5085 changes=1 final=1 [[5085, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=6559 changes=1 final=1 [[6559, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_319_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=684 changes=2 final=0 [[684, 0, 1], [2648, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_320_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=814 changes=1 final=1 [[814, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
