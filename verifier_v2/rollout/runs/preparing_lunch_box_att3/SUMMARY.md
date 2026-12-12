# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/preparing_lunch_box_att3

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| preparing_lunch_box_301_0 | True | 12368 | 12372 | False | 0.5 | 61.0 | 0.174 | ok |
| preparing_lunch_box_302_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 62.2 | 0.218 | ok |
| preparing_lunch_box_303_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 60.0 | 0.22 | ok |
| preparing_lunch_box_304_0 | True | 12368 | 12372 | False | 0.0 | 49.5 | 0.255 | ok |
| preparing_lunch_box_305_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 50.6 | 0.225 | ok |
| preparing_lunch_box_306_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 60.1 | 0.248 | ok |
| preparing_lunch_box_307_0 | True | 12368 | 12372 | False | 0.5 | 63.1 | 0.223 | ok |
| preparing_lunch_box_308_0 | True | 12368 | 12372 | False | 0.0 | 63.5 | 0.218 | ok |
| preparing_lunch_box_309_0 | True | 12368 | 12372 | False | 0.0 | 50.1 | 0.23 | ok |
| preparing_lunch_box_310_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 50.2 | 0.238 | ok |
| preparing_lunch_box_311_0 | True | 12368 | 12372 | False | 0.0 | 31.9 | 0.239 | ok |
| preparing_lunch_box_312_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 33.0 | 0.298 | ok |
| preparing_lunch_box_313_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 32.6 | 0.263 | ok |
| preparing_lunch_box_314_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 33.3 | 0.245 | ok |
| preparing_lunch_box_315_0 | True | 12368 | 12372 | False | 0.6666666666666666 | 31.6 | 0.264 | ok |
| preparing_lunch_box_316_0 | True | 12368 | 12372 | False | 0.0 | 33.8 | 0.307 | ok |
| preparing_lunch_box_317_0 | True | 12368 | 12372 | False | 0.5 | 34.4 | 0.295 | ok |
| preparing_lunch_box_318_0 | True | 12368 | 12372 | False | 0.5 | 33.7 | 0.302 | ok |
| preparing_lunch_box_319_0 | True | 12368 | 12372 | False | 0.0 | 30.4 | 0.229 | ok |
| preparing_lunch_box_320_0 | True | 12368 | 12372 | False | 0.5 | 29.6 | 0.22 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**preparing_lunch_box_301_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=12169 changes=1 final=1 [[12169, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=7874 changes=1 final=1 [[7874, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=10232 changes=1 final=1 [[10232, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_302_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4111 changes=1 final=1 [[4111, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_303_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=12290 changes=1 final=1 [[12290, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=9795 changes=21 final=1 [[9795, 0, 1], [9798, 1, 0], [9811, 0, 1], [9812, 1, 0], [9815, 0, 1], [9816, 1, 0]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_304_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=2384 changes=1 final=1 [[2384, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_305_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=6524 changes=1 final=1 [[6524, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=6005 changes=1 final=1 [[6005, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_306_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=5948 changes=5 final=1 [[5948, 0, 1], [8535, 1, 0], [9089, 0, 1], [9115, 1, 0], [9116, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3388 changes=1 final=1 [[3388, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=4726 changes=1 final=1 [[4726, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_307_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=3747 changes=1 final=1 [[3747, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=3462 changes=1 final=1 [[3462, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=11143 changes=1 final=1 [[11143, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_308_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=698 changes=2 final=0 [[698, 0, 1], [4200, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_309_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=1301 changes=1 final=1 [[1301, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_310_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=10635 changes=1 final=1 [[10635, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=8511 changes=1 final=1 [[8511, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_311_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=1113 changes=9 final=1 [[1113, 0, 1], [1134, 1, 0], [1135, 0, 1], [1138, 1, 0], [1139, 0, 1], [1143, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_312_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=10683 changes=1 final=1 [[10683, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_313_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=5374 changes=1 final=1 [[5374, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=4673 changes=1 final=1 [[4673, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_314_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4006 changes=1 final=1 [[4006, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_315_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=1025 changes=1 final=1 [[1025, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=11871 changes=1 final=1 [[11871, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=11647 changes=1 final=1 [[11647, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=9730 changes=1 final=1 [[9730, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=4693 changes=1 final=1 [[4693, 0, 1]]

**preparing_lunch_box_316_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_317_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=4359 changes=1 final=1 [[4359, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=4895 changes=1 final=1 [[4895, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3138 changes=1 final=1 [[3138, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_318_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=8089 changes=1 final=1 [[8089, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=7849 changes=1 final=1 [[7849, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=5539 changes=1 final=1 [[5539, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_319_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=1350 changes=1 final=1 [[1350, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_320_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=2758 changes=1 final=1 [[2758, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=9370 changes=1 final=1 [[9370, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=9051 changes=1 final=1 [[9051, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=6653 changes=1 final=1 [[6653, 0, 1]]

Partial/superseded attempts kept aside: 0 []
