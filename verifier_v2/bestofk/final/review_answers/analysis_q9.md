# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.

## Q9 per-atom end calls, preparing_lunch_box (oracle, so400m, proposed rule, primary episodes)

| atom | episodes | final_frame_visible | visible_somewhere | true_at_end | TP | FN | FP | TN | recall | specificity |
|---|---|---|---|---|---|---|---|---|---|---|
| inside(bottle__of__tea.n.01_1,packing_box.n.02_1) | 60 | 6 | 42 | 8 | 4 | 4 | 7 | 45 | 0.500 | 0.865 |
| inside(chocolate_chip_cookie.n.01_1,packing_box.n.02_1) | 60 | 13 | 54 | 15 | 14 | 1 | 8 | 37 | 0.933 | 0.822 |
| inside(club_sandwich.n.01_1,packing_box.n.02_1) | 60 | 12 | 60 | 26 | 25 | 1 | 10 | 24 | 0.962 | 0.706 |
| inside(half__apple.n.01_1,packing_box.n.02_1) | 60 | 10 | 54 | 24 | 22 | 2 | 7 | 29 | 0.917 | 0.806 |
| inside(half__apple.n.01_2,packing_box.n.02_1) | 60 | 10 | 53 | 24 | 22 | 2 | 4 | 32 | 0.917 | 0.889 |
| open(electric_refrigerator.n.01_1) | 60 | 20 | 48 | 35 | 13 | 22 | 0 | 25 | 0.371 | 1.000 |

## Q9 per-atom end calls, collecting_childrens_toys (oracle, so400m, proposed rule, primary episodes)

| atom | episodes | final_frame_visible | visible_somewhere | true_at_end | TP | FN | FP | TN | recall | specificity |
|---|---|---|---|---|---|---|---|---|---|---|
| inside(board_game.n.01_1,bookcase.n.01_1) | 30 | 3 | 11 | 4 | 3 | 1 | 2 | 24 | 0.750 | 0.923 |
| inside(board_game.n.01_1,bookcase.n.01_2) | 30 | 3 | 23 | 0 | 0 | 0 | 4 | 26 | nan | 0.867 |
| inside(board_game.n.01_2,bookcase.n.01_1) | 30 | 5 | 27 | 14 | 9 | 5 | 1 | 15 | 0.643 | 0.938 |
| inside(board_game.n.01_2,bookcase.n.01_2) | 30 | 6 | 28 | 0 | 0 | 0 | 3 | 27 | nan | 0.900 |
| inside(die.n.01_1,bookcase.n.01_1) | 30 | 2 | 27 | 20 | 19 | 1 | 1 | 9 | 0.950 | 0.900 |
| inside(die.n.01_1,bookcase.n.01_2) | 30 | 4 | 28 | 0 | 0 | 0 | 16 | 14 | nan | 0.467 |
| inside(die.n.01_2,bookcase.n.01_1) | 30 | 2 | 27 | 20 | 19 | 1 | 3 | 7 | 0.950 | 0.700 |
| inside(die.n.01_2,bookcase.n.01_2) | 30 | 4 | 28 | 0 | 0 | 0 | 16 | 14 | nan | 0.467 |
| inside(teddy.n.01_1,bookcase.n.01_1) | 30 | 2 | 26 | 22 | 20 | 2 | 4 | 4 | 0.909 | 0.500 |
| inside(teddy.n.01_1,bookcase.n.01_2) | 30 | 2 | 26 | 0 | 0 | 0 | 22 | 8 | nan | 0.267 |
| inside(teddy.n.01_2,bookcase.n.01_1) | 30 | 2 | 25 | 20 | 20 | 0 | 4 | 6 | 1.000 | 0.600 |
| inside(teddy.n.01_2,bookcase.n.01_2) | 30 | 3 | 26 | 0 | 0 | 0 | 17 | 13 | nan | 0.433 |
| inside(train_set.n.01_1,bookcase.n.01_1) | 30 | 1 | 12 | 2 | 2 | 0 | 2 | 26 | 1.000 | 0.929 |
| inside(train_set.n.01_1,bookcase.n.01_2) | 30 | 1 | 23 | 0 | 0 | 0 | 3 | 27 | nan | 0.900 |

