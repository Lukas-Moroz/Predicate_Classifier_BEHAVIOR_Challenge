# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.

## Q15 qualitative.pdf provenance
```
[
 {
  "panel": "(a) sim. crop: item inside,\ncalled inside (correct)",
  "run": "preparing_lunch_box_att3",
  "episode": "preparing_lunch_box_303_0",
  "step": 12368,
  "frame_rank": 4123,
  "is_final": true,
  "atom": "inside(half__apple.n.01_2,packing_box.n.02_1)",
  "query": "the half apple is inside the packing box",
  "sim_label": 1,
  "logit": 3.3694944381713867,
  "call": true,
  "crop": [
   248,
   392,
   499,
   637
  ],
  "image": "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/preparing_lunch_box_att3/shadow/preparing_lunch_box_303_0/frames/head/012368.jpg",
  "oracle_flags": ""
 },
 {
  "panel": "(b) radio ON at the end,\ncalled off (wrong)",
  "run": "turning_on_radio_sel1",
  "episode": "turning_on_radio_306_0",
  "step": 1445,
  "frame_rank": 482,
  "is_final": true,
  "atom": "toggled_on(radio_receiver.n.01_1)",
  "query": "the radio is turned on",
  "sim_label": 1,
  "logit": 1.3258135318756104,
  "call": false,
  "crop": [
   201,
   348,
   529,
   720
  ],
  "image": "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/turning_on_radio_sel1/shadow/turning_on_radio_306_0/frames/head/001445.jpg",
  "oracle_flags": ""
 },
 {
  "panel": "(c) OWLv2 $\\tau$=0.01 'detects' both\nnouns; objects not in view",
  "run": "preparing_lunch_box_att2",
  "episode": "preparing_lunch_box_309_0",
  "step": 1,
  "frame_rank": 0,
  "is_final": false,
  "atom": "inside(half__apple.n.01_1,packing_box.n.02_1)",
  "query": "the half apple is inside the packing box",
  "sim_label": 0,
  "logit": -0.33739250898361206,
  "call": true,
  "crop": [
   533,
   184,
   720,
   454
  ],
  "image": "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/preparing_lunch_box_att2/shadow/preparing_lunch_box_309_0/frames/head/000001.jpg",
  "oracle_flags": "not_visible"
 },
 {
  "panel": "(d) one detector crop for 3 cans;\ntruth 0/1/1, all called inside",
  "run": "picking_up_trash_sel1",
  "episode": "picking_up_trash_301_0",
  "step": 7875,
  "frame_rank": 2625,
  "is_final": false,
  "atom": "inside(can__of__soda.n.01_1,ashcan.n.01_1)",
  "query": "the can of soda is inside the trash can",
  "sim_label": 0,
  "logit": 4.645977973937988,
  "call": true,
  "crop": [
   274,
   454,
   456,
   672
  ],
  "image": "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/picking_up_trash_sel1/shadow/picking_up_trash_301_0/frames/head/007875.jpg",
  "oracle_flags": "not_visible"
 },
 {
  "panel": "(e) toy NOT in bookcase, called\ninside; union crop = full frame",
  "run": "collecting_childrens_toys_att1",
  "episode": "collecting_childrens_toys_304_0",
  "step": 28780,
  "frame_rank": 9594,
  "is_final": true,
  "atom": "inside(board_game.n.01_1,bookcase.n.01_1)",
  "query": "the board game is inside the bookcase",
  "sim_label": 0,
  "logit": -0.5938944220542908,
  "call": true,
  "crop": [
   0,
   0,
   720,
   720
  ],
  "image": "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs/collecting_childrens_toys_att1/shadow/collecting_childrens_toys_304_0/frames/head/028780.jpg",
  "oracle_flags": ""
 },
 {
  "panel": "(d) all atoms on that frame",
  "rows": [
   {
    "atom_key": "inside(can__of__soda.n.01_1,ashcan.n.01_1)",
    "label": 0,
    "logit": 4.645977973937988,
    "call": true
   },
   {
    "atom_key": "inside(can__of__soda.n.01_2,ashcan.n.01_1)",
    "label": 1,
    "logit": 4.645977973937988,
    "call": true
   },
   {
    "atom_key": "inside(can__of__soda.n.01_3,ashcan.n.01_1)",
    "label": 1,
    "logit": 4.645977973937988,
    "call": true
   }
  ]
 }
]
```

