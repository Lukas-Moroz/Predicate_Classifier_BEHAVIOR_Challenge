# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.

## Q4 start/never-visible atoms (oracle, so400m, primary episodes)

| task | atoms | no_visible_frame_in_first10 | never_visible | final_frame_visible |
|---|---|---|---|---|
| collecting_childrens_toys | 420 | 420 | 83 | 40 |
| picking_up_toys | 360 | 279 | 76 | 70 |
| picking_up_trash | 180 | 174 | 27 | 104 |
| preparing_lunch_box | 360 | 333 | 49 | 71 |
| sorting_vegetables | 1170 | 1167 | 178 | 241 |
| turning_on_radio | 60 | 39 | 0 | 54 |

## Q5 lunch-box negated atom
```
{
 "episodes": 60,
 "open_label_at_first_saved_frame": {
  "0": 60
 },
 "polarity": {
  "0": 60
 },
 "truth_end_not_open": {
  "1": 35,
  "0": 25
 },
 "start_call_satisfied": {
  "false": 33,
  "true": 27
 },
 "end_proposed_satisfied": {
  "false": 47,
  "true": 13
 },
 "atom_keys": [
  "open(electric_refrigerator.n.01_1)"
 ]
}
```

