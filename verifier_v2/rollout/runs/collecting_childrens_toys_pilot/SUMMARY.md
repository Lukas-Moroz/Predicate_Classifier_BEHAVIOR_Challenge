# Shadow run summary: /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/collecting_childrens_toys_pilot

| episode | done | steps | frames | success | q | wall min | pred ms | render? |
|---|---|---|---|---|---|---|---|---|
| collecting_childrens_toys_301_0 | True | 28780 | 28785 | False | 0.7142857142857143 | 65.6 | 0.479 | ok |

Per-atom simulator truth (first true step, number of value changes, final value; null = unknown):

**collecting_childrens_toys_301_0**
- `inside(die.n.01_1,bookcase.n.01_1)` [ok] first_true=6107 changes=1 final=1 [[6107, 0, 1]]
- `inside(die.n.01_1,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(die.n.01_2,bookcase.n.01_1)` [ok] first_true=6535 changes=1 final=1 [[6535, 0, 1]]
- `inside(die.n.01_2,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(teddy.n.01_1,bookcase.n.01_1)` [ok] first_true=4141 changes=3 final=1 [[4141, 0, 1], [4144, 1, 0], [4146, 0, 1]]
- `inside(teddy.n.01_1,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(teddy.n.01_2,bookcase.n.01_1)` [ok] first_true=3197 changes=1 final=1 [[3197, 0, 1]]
- `inside(teddy.n.01_2,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,bookcase.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_1,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(board_game.n.01_2,bookcase.n.01_1)` [ok] first_true=8763 changes=1 final=1 [[8763, 0, 1]]
- `inside(board_game.n.01_2,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []
- `inside(train_set.n.01_1,bookcase.n.01_1)` [ok] first_true=None changes=0 final=0 []
- `inside(train_set.n.01_1,bookcase.n.01_2)` [ok] first_true=None changes=0 final=0 []

Partial/superseded attempts kept aside: 0 []
