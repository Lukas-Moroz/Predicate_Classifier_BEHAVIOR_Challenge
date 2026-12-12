# Shadow pilot result: task 25, job 15693029 (2026-12-01)

Run: `runs/clearing_food_from_table_into_fridge_pilot/`. Instance 301, π0.5 `pi05-b1kpt50-cs32`, unchanged team eval.
Facts from `SUMMARY.md` [V]: 19,603 steps (benchmark limit), 93 min wall time, render ok, success False, q = 0.
6,536 head frames, 19,608 frames in total across 3 cameras. Logger cost 0.3 ms/step for the atoms.

## What happened
π0.5 never opened the fridge. All 7 logged atoms (`open(fridge)`, `inside(tupperware_i, fridge)`, `inside(food, tupperware_i)`)
were 0 at every step, with no transitions and no nulls. The pipeline worked: server, sim, logger, frames, watchdog,
summary. The policy failed the task. This matches the team's KOA record: pi05-b1kpt50-cs32 has nonzero q on KOA
only for turning_on_radio and picking_up_trash, the only two tasks it was ever evaluated on there (see README
§"Tasks with evidence of real state changes").

## Why the run is still useful: a false-positive test
Simulator truth is "fridge closed, nothing inside" for the whole rollout. Every verifier positive on these frames is
therefore a false alarm. Measure it on frames where the fridge is visible:
- OPEN: P(open) on fridge crops should stay below threshold. Report the false-positive rate per frame, and the longest
  run of consecutive positives, because a k-frame latch (PROTOCOL_V3 M4) would fire on such a run.
- INSIDE (if INSIDE is visually verified): `inside(tupperware, fridge)` should be 0 throughout.
These are policy-rollout frames: new instance 301, policy-induced viewpoints, approach/hover near the fridge. They
are a different distribution from the demo test sets.

Caveats:
- One episode, one instance. There are only negatives, so balanced accuracy, AUROC and recall cannot be computed.
- Task 25 is an OPEN **training** task (data/ and data_open_v2/). This is an in-task, new-instance negative test,
  not a held-out-task test.
- Fridge visibility has not been checked. Project the fridge box from the logged `cam.head.view` +
  `cameras.head.cameraProjection` and `obj_pose`, then apply the demo set's visibility/clipping QC before
  counting frames. Unknown how many of the 6,536 head frames show the fridge.
