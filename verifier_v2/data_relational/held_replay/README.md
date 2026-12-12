# held_replay: held-object (assisted-grasp) state for inside_v2_truth rows — built on CPU, no replay needed

Written 2026-12-01 by a Claude fork. Only this folder was written; train_sets/ and the replay scripts are untouched. No jobs were submitted.

## Source (verified)
- OmniGibson `Robot.serialize` (OmniGibson/omnigibson/robots/robot.py:96-102, 1123-1169, repo c26ec0574) appends a block for each arm holding an object:
  `[_AG_MAGIC = 1e8+123456, arm_idx, obj_uuid, link_idx, 15 more floats]`. Arms that hold nothing are omitted.
  uuid = float32(md5(name) % 1e8), the same as data_open_v2/scripts/extract_states.py. R1Pro arm 0 = left, 1 = right.
- This is the "grasp payload" that FEASIBILITY.md's pose parser deliberately skipped. It is in every raw demo HDF5, so no simulator replay is needed.
- Rows use the sidecar's own `raw_group`/`raw_row` (the f-2 alignment the labels already use).

## Output
- `held_state.parquet` (sha256 705fea459122524294cd03fdd76dedec65066c8c39b61beda615cb54c4048b5a), one row per inside_v2_truth sample_id (56,765 rows; held-out task 85 rows included, so filter them as usual).
  Columns: held_left, held_right (object names or ""), item_held / container_held (is the 1st / 2nd arg held), any_held, robot_in_row.
- `held_state.json`: per-episode report and summary counts. Rebuild with `./run_py.sh build_held.py held_state.parquet` (~1 min, CPU).

## Checks
- 52 episodes. The robot is present in every needed row, and the held fraction per episode is 0.44–0.96.
- 612 unresolved UUIDs, all in task 62 (halve_an_egg). There are two consistent unknown objects, very likely egg halves created at runtime, so they're not in the registry.
  The task-62 inside pair is carving_knife_234 → sink, and the knife's UUID resolves, so item_held is unaffected. The unknown names are kept as "?<uuid>".
- `held_sheet.png` (20 tiles, pool tasks only):
  - "HELD@OPENING y0" tiles show the gripper holding the item at the container mouth, label 0. Examples: tupperware at the fridge shelf, plate at the microwave opening, knife over the sink, toy at the box rim.
  - "held far" tiles show the item carried away from the container.
  - "not held near-rim" tiles show items resting at the edge.
  - "held inside y1" tiles show the item held with its center already in the cavity.
  - All 20 tiles are consistent with the field.

## Counts (from held_state.json)
- item_held: 18,118 rows. container_held: 239. item_held with label 1: 1,993 (the item is still in hand as it enters the cavity).
- Candidate "held at/above the opening" (label 0, item_held, cavity_margin_m in [-0.05, 0]): 833 rows.
  By split: train 494, val 78, test_episode 86, test_heldout_task 175. By task: 50:130, 54:136, 62:102, 67:57, 70:138, 85:175, 91:95.
- The [-5 cm, 0] margin matches window B's PROTOCOL.md rule. The rule's final form is B's decision. This folder only supplies the held field.
