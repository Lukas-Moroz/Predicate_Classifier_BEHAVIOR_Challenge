# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/preparing_lunch_box_att1

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| preparing_lunch_box_301_0 | True | 12368 | 12372 | False | 0.6666666666666666 | 33.1 | 0.308 | ok |
| preparing_lunch_box_302_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 33.1 | 0.288 | ok |
| preparing_lunch_box_303_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 51.5 | 0.247 | ok |
| preparing_lunch_box_304_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 61.6 | 0.224 | ok |
| preparing_lunch_box_305_0 | True | 12368 | 12372 | False | 0.5 | 52.8 | 0.235 | ok |
| preparing_lunch_box_306_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 51.5 | 0.245 | ok |
| preparing_lunch_box_307_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 60.0 | 0.217 | ok |
| preparing_lunch_box_308_0 | True | 12368 | 12372 | False | 0.5 | 62.2 | 0.223 | ok |
| preparing_lunch_box_309_0 | True | 12368 | 12372 | False | 0.0 | 32.8 | 0.288 | ok |
| preparing_lunch_box_310_0 | True | 12368 | 12372 | False | 0.3333333333333333 | 32.3 | 0.293 | ok |
| preparing_lunch_box_311_0 | True | 12368 | 12372 | False | 0.0 | 33.7 | 0.304 | ok |
| preparing_lunch_box_312_0 | True | 12368 | 12372 | False | 0.0 | 38.2 | 0.271 | ok |
| preparing_lunch_box_313_0 | True | 12368 | 12372 | False | 0.0 | 32.1 | 0.243 | ok |
| preparing_lunch_box_314_0 | True | 12368 | 12372 | False | 0.5 | 33.8 | 0.277 | ok |
| preparing_lunch_box_315_0 | True | 12368 | 12372 | False | 0.6666666666666666 | 34.6 | 0.299 | ok |
| preparing_lunch_box_316_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 31.8 | 0.301 | ok |
| preparing_lunch_box_317_0 | True | 12368 | 12372 | False | 0.6666666666666666 | 33.2 | 0.289 | ok |
| preparing_lunch_box_318_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 32.2 | 0.261 | ok |
| preparing_lunch_box_319_0 | True | 12368 | 12372 | False | 0.0 | 32.6 | 0.307 | ok |
| preparing_lunch_box_320_0 | True | 12368 | 12372 | False | 0.16666666666666666 | 33.3 | 0.269 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**preparing_lunch_box_301_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=10097 changes=3 final=1 [[10097, 0, 1], [10402, 1, 0], [10426, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=8890 changes=1 final=1 [[8890, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=8510 changes=1 final=1 [[8510, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3329 changes=7 final=1 [[3329, 0, 1], [3331, 1, 0], [3333, 0, 1], [3334, 1, 0], [3336, 0, 1], [3341, 1, 0]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=5540 changes=1 final=1 [[5540, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_302_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=7313 changes=1 final=1 [[7313, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=5996 changes=1 final=1 [[5996, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=6241 changes=7 final=1 [[6241, 0, 1], [6242, 1, 0], [6243, 0, 1], [6244, 1, 0], [6252, 0, 1], [6254, 1, 0]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_303_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=5115 changes=1 final=1 [[5115, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=5344 changes=1 final=1 [[5344, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_304_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=7589 changes=1 final=1 [[7589, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=5988 changes=1 final=1 [[5988, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_305_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=921 changes=1 final=1 [[921, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=6266 changes=1 final=1 [[6266, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=6056 changes=1 final=1 [[6056, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=3932 changes=1 final=1 [[3932, 0, 1]]

**preparing_lunch_box_306_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=10886 changes=1 final=1 [[10886, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_307_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=8384 changes=1 final=1 [[8384, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=7234 changes=1 final=1 [[7234, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=6987 changes=1 final=1 [[6987, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_308_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=10373 changes=1 final=1 [[10373, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=10238 changes=1 final=1 [[10238, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4863 changes=1 final=1 [[4863, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_309_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=734 changes=1 final=1 [[734, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_310_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=8408 changes=1 final=1 [[8408, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=5820 changes=1 final=1 [[5820, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_311_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=466 changes=1 final=1 [[466, 0, 1]]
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
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_313_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_314_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=6120 changes=1 final=1 [[6120, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=3878 changes=1 final=1 [[3878, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=3641 changes=1 final=1 [[3641, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=4854 changes=1 final=1 [[4854, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_315_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=9246 changes=3 final=1 [[9246, 0, 1], [9247, 1, 0], [9971, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=4793 changes=1 final=1 [[4793, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=4442 changes=1 final=1 [[4442, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3283 changes=1 final=1 [[3283, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=7108 changes=1 final=1 [[7108, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_316_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=855 changes=21 final=1 [[855, 0, 1], [1331, 1, 0], [1332, 0, 1], [1334, 1, 0], [1335, 0, 1], [1336, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=10746 changes=1 final=1 [[10746, 0, 1]]

**preparing_lunch_box_317_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=5391 changes=1 final=1 [[5391, 0, 1]]
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=5233 changes=1 final=1 [[5233, 0, 1]]
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=3815 changes=1 final=1 [[3815, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=8551 changes=1 final=1 [[8551, 0, 1]]
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_318_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=6748 changes=1 final=1 [[6748, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=5571 changes=1 final=1 [[5571, 0, 1]]
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_319_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=737 changes=1 final=1 [[737, 0, 1]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []

**preparing_lunch_box_320_0**
- `open(electric_refrigerator.n.01_1)` [ok] first_true=697 changes=2 final=0 [[697, 0, 1], [3129, 1, 0]]
- `inside(half__apple.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(half__apple.n.01_2,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(club_sandwich.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1)` [ok] first_true=None changes=0 final=0 []
- `inside(bottle__of__tea.n.01_1,packing_box.n.02_1)` [ok] first_true=8917 changes=1 final=1 [[8917, 0, 1]]

Partial/superseded attempts kept aside: 5 ['preparing_lunch_box_302_0.partial-20261207T010331', 'preparing_lunch_box_302_0.partial-20261207T095532', 'preparing_lunch_box_309_0.partial-20261207T013643', 'preparing_lunch_box_309_0.partial-20261207T095608', 'preparing_lunch_box_310_0.partial-20261207T095612']
