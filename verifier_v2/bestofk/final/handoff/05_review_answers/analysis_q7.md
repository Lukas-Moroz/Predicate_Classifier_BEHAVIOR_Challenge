# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.

## Q7 detector noun prompts per task (detector_extra.nouns, primary detector tables)
```
{
 "picking_up_toys": [
  "board game,toy box",
  "jigsaw puzzle,toy box",
  "tennis ball,toy box"
 ],
 "picking_up_trash": [
  "can of soda,trash can"
 ],
 "preparing_lunch_box": [
  "bottle of tea,packing box",
  "chocolate chip cookie,packing box",
  "club sandwich,packing box",
  "fridge",
  "half apple,packing box"
 ],
 "turning_on_radio": [
  "radio"
 ],
 "sorting_vegetables": [
  "bok choy,mixing bowl",
  "broccoli,mixing bowl",
  "leek,mixing bowl",
  "sweet corn,mixing bowl",
  "vidalia onion,mixing bowl"
 ],
 "collecting_childrens_toys": [
  "board game,bookcase",
  "dice,bookcase",
  "teddy bear,bookcase",
  "toy train,bookcase"
 ]
}
```

detector-visible vs oracle-visible frame rates (select manifests)
```
{
 "detsel_b1_20261207": {
  "detvis_rate_by_task": {
   "picking_up_toys": 0.955,
   "picking_up_trash": 0.891,
   "preparing_lunch_box": 0.785,
   "turning_on_radio": 0.996
  },
  "oracle_vis_rate_by_task": {
   "picking_up_toys": 0.209,
   "picking_up_trash": 0.432,
   "preparing_lunch_box": 0.241,
   "turning_on_radio": 0.865
  },
  "atoms_never_detvis": 0,
  "atoms": 784
 },
 "detsel_b2_20261207b": {
  "detvis_rate_by_task": {
   "picking_up_toys": 0.953,
   "preparing_lunch_box": 0.948
  },
  "oracle_vis_rate_by_task": {
   "picking_up_toys": 0.212,
   "preparing_lunch_box": 0.049
  },
  "atoms_never_detvis": 0,
  "atoms": 138
 },
 "detsel_toysnew_20261208": {
  "detvis_rate_by_task": {
   "picking_up_toys": 0.955
  },
  "oracle_vis_rate_by_task": {
   "picking_up_toys": 0.202
  },
  "atoms_never_detvis": 0,
  "atoms": 180
 },
 "detsel_sorting_20261209": {
  "detvis_rate_by_task": {
   "sorting_vegetables": 0.885
  },
  "oracle_vis_rate_by_task": {
   "sorting_vegetables": 0.232
  },
  "atoms_never_detvis": 0,
  "atoms": 1170
 },
 "detsel_collecting_20261209": {
  "detvis_rate_by_task": {
   "collecting_childrens_toys": 0.995
  },
  "oracle_vis_rate_by_task": {
   "collecting_childrens_toys": 0.121
  },
  "atoms_never_detvis": 0,
  "atoms": 420
 },
 "detsel_20261207_tau0.3": {
  "detvis_rate_by_task": {
   "picking_up_toys": 0.25,
   "picking_up_trash": 0.001,
   "preparing_lunch_box": 0.026,
   "turning_on_radio": 0.103
  },
  "oracle_vis_rate_by_task": {
   "picking_up_toys": 0.209,
   "picking_up_trash": 0.432,
   "preparing_lunch_box": 0.241,
   "turning_on_radio": 0.865
  },
  "atoms_never_detvis": 453,
  "atoms": 784
 },
 "detsel_b2_20261207_tau0.3": {
  "detvis_rate_by_task": {
   "picking_up_toys": 0.254,
   "preparing_lunch_box": 0.001
  },
  "oracle_vis_rate_by_task": {
   "picking_up_toys": 0.212,
   "preparing_lunch_box": 0.049
  },
  "atoms_never_detvis": 13,
  "atoms": 138
 },
 "detsel_toysnew_20261208_tau0.3": {
  "detvis_rate_by_task": {
   "picking_up_toys": 0.23
  },
  "oracle_vis_rate_by_task": {
   "picking_up_toys": 0.202
  },
  "atoms_never_detvis": 6,
  "atoms": 180
 },
 "detsel_sorting_20261209_tau0.3": {
  "detvis_rate_by_task": {
   "sorting_vegetables": 0.097
  },
  "oracle_vis_rate_by_task": {
   "sorting_vegetables": 0.232
  },
  "atoms_never_detvis": 213,
  "atoms": 1170
 },
 "detsel_collecting_20261209_tau0.3": {
  "detvis_rate_by_task": {
   "collecting_childrens_toys": 0.03
  },
  "oracle_vis_rate_by_task": {
   "collecting_childrens_toys": 0.121
  },
  "atoms_never_detvis": 108,
  "atoms": 420
 }
}
```

