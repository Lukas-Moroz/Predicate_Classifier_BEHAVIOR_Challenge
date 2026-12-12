# verifier_v2 / data_open_v2 — OPEN dataset scaled to 28 tasks, 4 scenes (built 2026-11-30/12-01)

CPU only, no simulator, no GPU. Labels come from recorded simulator joint state in the public BEHAVIOR-1K 2026 challenge
raw HDF5 (same method as `../data/DATA_REPORT.md`: Open rule of OmniGibson 3.9.2, joint limits from the asset USDs,
frame f ↔ raw row f−2, bbox-offset sign +1, depth-based visibility/occlusion QC). Nothing outside `data_open_v2/` was
modified or committed. Pipeline code was copied from `../data/scripts/` and extended (see "What changed").

## Use
- **`samples.parquet`** (389,898 rows) and **`samples_extra.parquet`**: same schema as `../data/samples.parquet`
  (README columns; sidecar keyed by `sample_id`). Contains **all 94,753 rows of `../data` unchanged** plus
  **295,145 rows of 22 new tasks** (138 new episodes, 188 episodes in total). `frame` is the frame index inside the mp4 at
  `video_path`. `video_path` is absolute into `data_open_v2/raw/`; some files there are symlinks into the raw folders of
  `data/`, `data_relational/`, `data_state/`, so do not move those folders.
- Recommended training/eval filter (as before): `label != -1` and `near_occluder` not in `flags`. Report `flags == ""`
  (114,030 rows) separately. Crops are simulator-projected oracle boxes (`crop_source = sim_projected`).
- `manifest.json`: sha256 of 1,050 input files (32.4 GB; pinned HF revisions: demos `4f50b447…`, rawdata `f9d29011…`,
  asset zip `9f0d57d4…`), the asset USD/metadata files read, the reused `../data` outputs, and all outputs.
- Contact sheets for the new tasks (24 tiles each; green = projected box, yellow = crop):
  `evidence/contact_sheets/contact_task00NN.jpg`. Existing tasks: `../data/evidence/contact_sheets`.

## Coverage vs the target
| target | result |
|---|---|
| ≥ 15 tasks | **28** (6 existing + 22 new) |
| ≥ 4 scenes | **4**: house_double_floor_lower, house_single_floor, restaurant_diner, Rs_int |
| ≥ 6 object models | **14 target models** (17 counting distractor-only fqhdne, lsyzkh, xyejdx). New: jtqazu (diner fridge, in training) and bamfsz, jhymlr, slgzfc (Rs_int, held out) |
| ~6 episodes per task | 6 (8 for tasks 50, 62, 91, to inherit the `data_relational/` splits) |
| hold out 2–3 new tasks | **3: tasks 82, 83, 86, all Rs_int** (an unseen scene and 3 unseen cabinet models). Task 11 stays held out. |
| existing splits unchanged | asserted in `scripts/finalize_v2.py`: all existing episodes keep their split |
| same split as `data_relational/`, `data_state/` | tasks 50, 62, 91, 70 inherit (checked in `scripts/assemble_new.py`) |

**Task selection** (`evidence/open_skill_inventory.jsonl`: every `open`/`close` skill in the annotations of the first 8
episodes of all 100 tasks): every task whose annotated open/close target is a fridge, microwave, or top/bottom cabinet
(the categories the pipeline handles). **Not included** (documented, not guessed): tasks whose target is an oven, washer,
toolbox, laptop, door, car, sliding door, recycling bin or flip-up countertop (tasks 13–16, 19, 27, 29, 31–33, 61, 65, 66,
68, 71, 74, 75, 84, 85, 94, 98), and task 4 (its cabinet is the held-out model lkxmne). Oven/washer objects inside included
tasks are not queried. The pipeline's other-category objects were not extended, so "every task with an open goal" is only met
for the three handled categories.

## Splits
Whole episodes. Existing tasks keep the old split. New training tasks: the seeded rule of `../data` (1 val, 1 test_episode,
rest train), with tasks 50/62/91 forced to the splits already in `data_relational/`. Held out: tasks 82, 83, 86, and 11 (as
before). Every `lkxmne` row outside task 11 is still removed.

