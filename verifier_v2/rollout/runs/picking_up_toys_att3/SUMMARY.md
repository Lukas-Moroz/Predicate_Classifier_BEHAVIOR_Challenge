# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_toys_att3

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| picking_up_toys_301_0 | True | 28336 | 28341 | False | 0.0 | 65.6 | 0.334 | ok |
| picking_up_toys_302_0 | True | 28336 | 28341 | False | 0.6666666666666666 | 66.3 | 0.319 | ok |
| picking_up_toys_303_0 | True | 28336 | 28341 | False | 0.16666666666666666 | 71.0 | 0.325 | ok |
| picking_up_toys_304_0 | True | 28336 | 28341 | False | 0.0 | 72.3 | 0.356 | ok |
| picking_up_toys_305_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 68.2 | 0.315 | ok |
| picking_up_toys_306_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 78.7 | 0.383 | ok |
| picking_up_toys_307_0 | True | 28336 | 28341 | False | 0.16666666666666666 | 71.5 | 0.272 | ok |
| picking_up_toys_308_0 | True | 28336 | 28341 | False | 0.0 | 65.8 | 0.31 | ok |
| picking_up_toys_309_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 67.1 | 0.35 | ok |
| picking_up_toys_310_0 | True | 28336 | 28341 | False | 0.8333333333333334 | 62.5 | 0.271 | ok |
| picking_up_toys_311_0 | True | 28336 | 28341 | False | 0.8333333333333334 | 118.7 | 0.357 | ok |
| picking_up_toys_312_0 | True | 28336 | 28341 | False | 0.0 | 118.3 | 0.358 | ok |
| picking_up_toys_313_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 118.5 | 0.395 | ok |
| picking_up_toys_314_0 | True | 28336 | 28341 | False | 0.0 | 114.8 | 0.316 | ok |
| picking_up_toys_315_0 | True | 28336 | 28341 | False | 0.5 | 140.8 | 0.27 | ok |
| picking_up_toys_316_0 | True | 28336 | 28341 | False | 0.6666666666666666 | 134.8 | 0.299 | ok |
| picking_up_toys_317_0 | True | 28336 | 28341 | False | 0.3333333333333333 | 116.2 | 0.323 | ok |
| picking_up_toys_318_0 | True | 28336 | 28341 | False | 0.8333333333333334 | 114.3 | 0.285 | ok |
| picking_up_toys_319_0 | True | 28336 | 28341 | False | 0.0 | 109.1 | 0.247 | ok |
| picking_up_toys_320_0 | True | 28336 | 28341 | False | 0.5 | 114.1 | 0.267 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**picking_up_toys_301_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_302_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=6719 changes=1 final=1 [[6719, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=4093 changes=1 final=1 [[4093, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=10300 changes=1 final=1 [[10300, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=12542 changes=1 final=1 [[12542, 0, 1]]

**picking_up_toys_303_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=24129 changes=3 final=1 [[24129, 0, 1], [24132, 1, 0], [24133, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_304_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_305_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=19380 changes=11 final=1 [[19380, 0, 1], [19381, 1, 0], [19385, 0, 1], [19386, 1, 0], [19387, 0, 1], [19392, 1, 0]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=24118 changes=1 final=1 [[24118, 0, 1]]

**picking_up_toys_306_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=7228 changes=1 final=1 [[7228, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=25047 changes=1 final=1 [[25047, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_307_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=3643 changes=1 final=1 [[3643, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=16563 changes=16 final=0 [[16563, 0, 1], [16564, 1, 0], [16565, 0, 1], [16566, 1, 0], [16567, 0, 1], [16568, 1, 0]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_308_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_309_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=10847 changes=7 final=1 [[10847, 0, 1], [10848, 1, 0], [10849, 0, 1], [10850, 1, 0], [10856, 0, 1], [10857, 1, 0]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=24144 changes=75 final=1 [[24144, 0, 1], [24146, 1, 0], [24147, 0, 1], [24150, 1, 0], [24151, 0, 1], [24155, 1, 0]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_310_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=21842 changes=3 final=1 [[21842, 0, 1], [26669, 1, 0], [26671, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=18709 changes=1 final=1 [[18709, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=10680 changes=1 final=1 [[10680, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=13597 changes=1 final=1 [[13597, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=20157 changes=1 final=1 [[20157, 0, 1]]

**picking_up_toys_311_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=27272 changes=1 final=1 [[27272, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=12316 changes=1 final=1 [[12316, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=5033 changes=1 final=1 [[5033, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=22619 changes=1 final=1 [[22619, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=7476 changes=1 final=1 [[7476, 0, 1]]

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
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=3752 changes=1 final=1 [[3752, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=11993 changes=3 final=1 [[11993, 0, 1], [11995, 1, 0], [11998, 0, 1]]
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
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=20965 changes=1 final=1 [[20965, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=15343 changes=7 final=1 [[15343, 0, 1], [15344, 1, 0], [15346, 0, 1], [15370, 1, 0], [15371, 0, 1], [15375, 1, 0]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=17684 changes=5 final=1 [[17684, 0, 1], [17685, 1, 0], [17686, 0, 1], [17697, 1, 0], [17698, 0, 1]]

**picking_up_toys_316_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=26816 changes=1 final=1 [[26816, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=5832 changes=5 final=1 [[5832, 0, 1], [5833, 1, 0], [5869, 0, 1], [5870, 1, 0], [5872, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=18802 changes=1 final=1 [[18802, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=22358 changes=1 final=1 [[22358, 0, 1]]

**picking_up_toys_317_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=25051 changes=1 final=1 [[25051, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=18242 changes=1 final=1 [[18242, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []

**picking_up_toys_318_0**
- `inside(jigsaw_puzzle.n.01_1,toy_box.n.01_1)` [ok] first_true=5851 changes=1 final=1 [[5851, 0, 1]]
- `inside(jigsaw_puzzle.n.01_2,toy_box.n.01_1)` [ok] first_true=3327 changes=5 final=1 [[3327, 0, 1], [3329, 1, 0], [3338, 0, 1], [3339, 1, 0], [3340, 0, 1]]
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=24249 changes=1 final=1 [[24249, 0, 1]]
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=12221 changes=1 final=1 [[12221, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=4120 changes=1 final=1 [[4120, 0, 1]]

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
- `inside(board_game.n.01_1,toy_box.n.01_1)` [ok] first_true=3337 changes=3 final=1 [[3337, 0, 1], [3339, 1, 0], [3340, 0, 1]]
- `inside(board_game.n.01_2,toy_box.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_3,toy_box.n.01_1)` [ok] first_true=5283 changes=1 final=1 [[5283, 0, 1]]
- `inside(tennis_ball.n.01_1,toy_box.n.01_1)` [ok] first_true=14080 changes=1 final=1 [[14080, 0, 1]]

Partial/superseded attempts kept aside: 0 []
