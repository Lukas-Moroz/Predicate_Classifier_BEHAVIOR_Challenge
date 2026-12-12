# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_toys_att2

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_toys_301_0 | True | 28336 | 28341 | False | 0.0 | 72.5 | 0.356 | ok |
| picking_up_toys_302_0 | True | 28336 | 28341 | False | 0.8333333333333334 | 71.6 | 0.319 | ok |
| picking_up_toys_303_0 | True | 28336 | 28341 | False | 0.0 | 69.3 | 0.36 | ok |
| picking_up_toys_304_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 69.8 | 0.328 | ok |
| picking_up_toys_305_0 | True | 28336 | 28341 | False | 0.0 | 67.7 | 0.342 | ok |
| picking_up_toys_306_0 | True | 28336 | 28341 | False | 0.8333333333333334 | 73.7 | 0.359 | ok |
| picking_up_toys_307_0 | True | 28336 | 28341 | False | 0.5 | 65.9 | 0.331 | ok |
| picking_up_toys_308_0 | True | 28336 | 28341 | False | 0.0 | 74.8 | 0.337 | ok |
| picking_up_toys_309_0 | True | 28336 | 28341 | False | 0.0 | 67.4 | 0.372 | ok |
| picking_up_toys_310_0 | True | 28336 | 28341 | False | 0.0 | 63.7 | 0.31 | ok |
| picking_up_toys_311_0 | True | 28336 | 28341 | False | 0.0 | 118.2 | 0.361 | ok |
| picking_up_toys_312_0 | True | 28336 | 28341 | False | 0.0 | 117.1 | 0.366 | ok |
| picking_up_toys_313_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 117.3 | 0.385 | ok |
| picking_up_toys_314_0 | True | 28336 | 28341 | False | 0.0 | 121.5 | 0.329 | ok |
| picking_up_toys_315_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 130.2 | 0.31 | ok |
| picking_up_toys_316_0 | True | 28336 | 28341 | False | 0.8333333333333334 | 120.0 | 0.298 | ok |
| picking_up_toys_317_0 | True | 28336 | 28341 | False | 0.0 | 114.9 | 0.321 | ok |
| picking_up_toys_318_0 | True | 28336 | 28341 | False | 0.5 | 136.5 | 0.308 | ok |
| picking_up_toys_319_0 | True | 28336 | 28341 | False | 0.0 | 107.2 | 0.291 | ok |
| picking_up_toys_320_0 | True | 28336 | 28341 | False | 0.0 | 109.3 | 0.304 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_toys_301_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_302_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=8112 changes=1 final=1 [[8112, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=17699 changes=1 final=1 [[17699, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=4478 changes=3 final=1 [[4478, 0, 1], [4479, 1, 0], [4481, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=10787 changes=1 final=1 [[10787, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=12481 changes=3 final=1 [[12481, 0, 1], [12483, 1, 0], [12505, 0, 1]]

**picking_up_toys_303_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_304_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=24870 changes=1 final=1 [[24870, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=6641 changes=1 final=1 [[6641, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_305_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_306_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=21957 changes=1 final=1 [[21957, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=7777 changes=1 final=1 [[7777, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=5051 changes=1 final=1 [[5051, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=18846 changes=1 final=1 [[18846, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=20289 changes=1 final=1 [[20289, 0, 1]]

**picking_up_toys_307_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=21574 changes=1 final=1 [[21574, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=10879 changes=1 final=1 [[10879, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=12379 changes=13 final=1 [[12379, 0, 1], [12385, 1, 0], [12387, 0, 1], [12388, 1, 0], [12390, 0, 1], [12391, 1, 0]]

**picking_up_toys_308_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=7482 changes=2 final=0 [[7482, 0, 1], [15962, 1, 0]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=11072 changes=2 final=0 [[11072, 0, 1], [15958, 1, 0]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_309_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_310_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_311_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_312_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_313_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=3946 changes=3 final=1 [[3946, 0, 1], [3948, 1, 0], [3949, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=7897 changes=1 final=1 [[7897, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_314_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_315_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=11966 changes=3 final=1 [[11966, 0, 1], [11968, 1, 0], [11974, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=6034 changes=1 final=1 [[6034, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_316_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=17609 changes=1 final=1 [[17609, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=19736 changes=1 final=1 [[19736, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=11002 changes=1 final=1 [[11002, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=15363 changes=1 final=1 [[15363, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=21247 changes=1 final=1 [[21247, 0, 1]]

**picking_up_toys_317_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_318_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=21539 changes=1 final=1 [[21539, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=19133 changes=1 final=1 [[19133, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=22321 changes=5 final=1 [[22321, 0, 1], [22324, 1, 0], [22325, 0, 1], [22334, 1, 0], [22335, 0, 1]]

**picking_up_toys_319_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_320_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
