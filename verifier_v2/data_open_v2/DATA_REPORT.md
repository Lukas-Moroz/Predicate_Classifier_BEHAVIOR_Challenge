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

## Counts

### Rows per task × split (label −1 / 0 / 1)

| task | name | scene | new | train | val | test_episode | heldout | target models |
|---|---|---|---|---|---|---|---|---|
| 2 | putting_away_Halloween_decorations | house_double_floor_lower | old | 70/6935/4196 | 5/766/807 | 6/1372/626 | – | rhdbzv |
| 3 | cleaning_up_plates_and_food | house_double_floor_lower | new | 20/2855/1878 | 7/727/356 | 8/1482/928 | – | petcxr |
| 8 | rearranging_kitchen_furniture | house_double_floor_lower | old | 58/4006/3748 | 16/573/625 | 16/2629/1692 | – | tynnnw |
| 11 | putting_dishes_away_after_cleaning | house_single_floor | old | – | – | – | 65/18604/5044 | lkxmne |
| 12 | preparing_lunch_box | house_single_floor | new | 31/5511/712 | 12/1261/405 | 4/1324/206 | – | dszchb |
| 17 | bringing_water | house_single_floor | new | 31/4245/1819 | 21/1374/546 | 9/1013/381 | – | dszchb |
| 24 | storing_food | house_single_floor | new | 19/11359/5454 | 5/2698/1231 | 5/2650/1205 | – | fancyy |
| 25 | clearing_food_from_table_into_fridge | house_double_floor_lower | old | 44/10620/2495 | 13/1297/294 | 9/1833/380 | – | petcxr |
| 40 | make_microwave_popcorn | house_double_floor_lower | new | 15/2523/794 | 2/646/177 | 3/784/221 | – | hjjxmi |
| 41 | cook_cabbage | house_single_floor | new | 37/11296/1543 | 13/3275/472 | 14/2797/387 | – | dszchb |
| 43 | slicing_vegetables | house_single_floor | new | 39/10960/3285 | 5/3125/932 | 4/2931/814 | – | dszchb |
| 45 | cook_hot_dogs | house_single_floor | new | 93/6947/2401 | 19/1802/686 | 24/1783/640 | – | abzvij,dszchb |
| 46 | cook_bacon | house_single_floor | new | 34/6594/1298 | 9/1876/387 | 12/1811/326 | – | dszchb |
| 47 | freeze_pies | house_single_floor | new | 172/9885/3750 | 23/1789/658 | 37/2281/942 | – | dszchb,gjeoer |
| 48 | canning_food | house_single_floor | new | 123/12619/3262 | 60/3185/754 | 37/4019/1101 | – | dszchb,fancyy |
| 49 | make_pizza | house_double_floor_lower | new | 41/7108/1729 | 21/2289/671 | 6/1641/301 | – | petcxr |
| 50 | freeze_fruit | house_single_floor | new | 82/13077/3672 | 13/1571/616 | 8/1280/542 | – | dszchb,gjeoer |
| 51 | cook_a_brisket | house_double_floor_lower | new | 30/2700/1233 | 12/715/326 | 6/987/316 | – | petcxr |
| 62 | halve_an_egg | house_single_floor | new | 44/8788/1182 | 8/1601/194 | 6/1168/179 | – | dszchb |
| 64 | setting_the_table | house_single_floor | new | 35/12241/1197 | 7/2512/285 | 4/2385/212 | – | dszchb |
| 67 | boxing_food_after_dinner | house_single_floor | old | 79/6775/2091 | 14/965/377 | 13/1130/369 | – | dszchb,rkgjer |
| 70 | thawing_frozen_food | house_double_floor_lower | old | 165/6154/3994 | 9/1026/582 | 9/1297/860 | – | hjjxmi,petcxr |
| 72 | cook_a_frozen_pie | restaurant_diner | new | 133/2974/1448 | 27/729/409 | 7/610/331 | – | jtqazu |
| 82 | store_batteries | Rs_int | new | – | – | – | 18/10192/1213 | bamfsz,jhymlr |
| 83 | store_honey | Rs_int | new | – | – | – | 23/11746/462 | slgzfc |
| 86 | make_gift_bags_for_baby_showers | Rs_int | new | – | – | – | 28/5539/1750 | jhymlr |
| 91 | store_produce | restaurant_diner | new | 123/3617/1954 | 89/1039/422 | 10/838/491 | – | jtqazu |
| 95 | cook_brussels_sprouts | restaurant_diner | new | 98/2661/874 | 18/570/251 | 11/843/231 | – | jtqazu |

### Rows per scene × split × label

| scene | split | −1 | 0 | 1 |
|---|---|---:|---:|---:|
| Rs_int | test_heldout_task | 69 | 27477 | 3425 |
| house_double_floor_lower | test_episode | 63 | 12025 | 5324 |
| house_double_floor_lower | train | 443 | 42901 | 20067 |
| house_double_floor_lower | val | 85 | 8039 | 3838 |
| house_single_floor | test_episode | 177 | 26572 | 7304 |
| house_single_floor | test_heldout_task | 65 | 18604 | 5044 |
| house_single_floor | train | 819 | 120297 | 31666 |
| house_single_floor | val | 209 | 27034 | 7543 |
| restaurant_diner | test_episode | 28 | 2291 | 1053 |
| restaurant_diner | train | 354 | 9252 | 4276 |
| restaurant_diner | val | 134 | 2338 | 1082 |

### Rows per split × label

| split | −1 | 0 | 1 | all | clean (flags=="") |
|---|---:|---:|---:|---:|---:|
| test_episode | 268 | 40888 | 13681 | 54837 | 15688 |
| test_heldout_task | 134 | 46081 | 8469 | 54684 | 23046 |
| train | 1616 | 172450 | 56009 | 230075 | 63045 |
| val | 428 | 37411 | 12463 | 50302 | 12251 |
| all | 2446 | 296830 | 90622 | 389898 | 114030 |

### Target models (role=target) × scene, with episodes

| model | category | scenes | tasks | split(s) |
|---|---|---|---|---|
| abzvij | microwave | house_single_floor | 45 | test_episode,train,val |
| bamfsz | bottom_cabinet | Rs_int | 82 | test_heldout_task |
| dszchb | fridge | house_single_floor | 12,17,41,43,45,46,47,48,50,62,64,67 | test_episode,train,val |
| fancyy | bottom_cabinet | house_single_floor | 24,48 | test_episode,train,val |
| gjeoer | bottom_cabinet_no_top | house_single_floor | 47,50 | test_episode,train,val |
| hjjxmi | microwave | house_double_floor_lower | 40,70 | test_episode,train,val |
| jhymlr | bottom_cabinet | Rs_int | 82,86 | test_heldout_task |
| jtqazu | fridge | restaurant_diner | 72,91,95 | test_episode,train,val |
| lkxmne | top_cabinet | house_single_floor | 11 | test_heldout_task |
| petcxr | fridge | house_double_floor_lower | 3,25,49,51,70 | test_episode,train,val |
| rhdbzv | bottom_cabinet | house_double_floor_lower | 2 | test_episode,train,val |
| rkgjer | bottom_cabinet_no_top | house_single_floor | 67 | test_episode,train,val |
| slgzfc | bottom_cabinet | Rs_int | 83 | test_heldout_task |
| tynnnw | top_cabinet | house_double_floor_lower | 8 | test_episode,train,val |

### Flag counts (new rows only)

|                       |   count |
|:----------------------|--------:|
| crop_clipped          |  184258 |
| near_occluder         |   40244 |
| partly_occluded       |   23293 |
| near_threshold        |    2302 |
| near_threshold_strict |    1836 |
| limit_sensitive       |    1836 |
| transition_window     |    1241 |
| offset_ambiguous      |     427 |

new rows: 295145  near_occluder rows by label: {0: 35955, 1: 4247, -1: 42}
episodes new: 138  all: 188

## What changed vs `../data/scripts` (all in `scripts/`, originals untouched)
- `tasks_config.py` (task list, held-out list), `fetch_task.py` / `fetch_meta_all.py` / `fetch_all_new.sh` (pinned downloads; reuse by symlink),
  `inventory.py` (open/close skill inventory), `common.py` (task registry from `work/tasks.json`), `build_candidates.py`
  (per-task, model exclusion log, generic `cabinet` target alias, non-uniform-scale prismatic limits), `assemble_new.py`
  (per-task candidate + depth files, inherited splits), `finalize_v2.py` (merge with `../data` + invariants),
  `make_manifest.py`, `contact_sheets.py` (new tasks only), `run_task.sh` + `run_tasks.sbatch` (Slurm array, one task per element).
- Target resolution: the generic annotated object `cabinet` now resolves to all top/bottom cabinet instances (task 83).
- **Non-uniformly scaled prismatic objects (Rs_int drawer cabinets bamfsz, jhymlr, slgzfc).** The old code asserted uniform scale.
  Now the limit is scaled along the joint axis in the object frame, as `EntityPrim._update_joint_limits` does: axis index =
  argmax|R(link orientation ⊗ localRot0)·e_axis|, read from the USD (`evidence/usd_axes_prismatic_local3.9.0.json`): all three
  models have X axis and identity rotations, so scale[0] is used. **Not independently verified**: the recorded drawers
  never reach their limits (max 0.16–0.20 m, `evidence/prismatic_scale_axis_check.txt`). The 5 % open threshold is ≈0.02 m
  under any axis choice, far below those positions, so only near-threshold rows could change (they carry
  `near_threshold`/`near_threshold_strict`/`limit_sensitive`, strict ones are −1).
- No model was dropped for missing limits: `work/cand_task*.parquet.excluded_models.json` are all empty and no model has `openable_both_sides`.

## Verification
- **Limits** for the 7 new models (`evidence/usd_open_meta_new_local3.9.0.json`) equal the archived 3.7.2rc1 builds in joint names, count and
  upper limits (`evidence/usd_open_meta_new_3.7.2rc1.json`; comparison done interactively during the build, output not saved as a file; both JSONs are kept). The encrypted-file **md5 differs from the archive for all 7**,
  and I did not look up which build each recording used (`expected_file_hash`), so the recorded build is unmatched, as already for several old assets.
- **Frame ↔ row offset** (`scripts/check_offset.py`, `evidence/offset_check_task{0003,0012,0072,0082,0086,0091}.jsonl`, 1 episode per task was produced although 2 were requested): whole-image vs base ego-motion peaks at **−2 in 6/6** episodes (shallow peaks, as before).
  The target-ROI check is weak here: task 3 peaks at +1 (corr .211 vs .202 at −2), task 12 at −1, task 82 at −1, task 91 at −2; tasks 72 and 86
  had no target motion in the checked window (n = 0). I therefore rely on the ego-motion result plus the earlier OPEN validation and keep f−2 everywhere;
  ±1-row disagreement is what `offset_ambiguous` (−1) already covers.
- **Targets**: every episode has at least one moving target (`work/cand_task*.episode_label_log.jsonl`); targets that never open: `bottom_cabinet_bamfsz_1`
  (task 82) and `fridge_jtqazu_1` (task 91), labelled by the same rule. Only one object starts open: `microwave_abzvij_0` in task 12 ep 2401
  (open at start and at end; label kept).
- **Visual QC**: I looked at the contact sheets of tasks 82 (Rs_int) and 91 (restaurant_diner): boxes land on the intended furniture, open drawers/doors
  are visible when label = 1, closed when 0. The other 20 new sheets were generated but **not inspected**.
- Merge invariants asserted in `finalize_v2.py`: no task overlap with `../data`; existing episodes keep their split; each episode is in one split;
  held-out tasks have only held-out episodes; no lkxmne row outside task 11; `sample_id` unique and identical in both parquet files.
- Depth QC dropped 9,230 of 304,375 new candidate rows (not visible); closed-row depth consistency median 0.75 (old build 0.85;
  lower than before; probably because a single AABB models large or multi-part furniture coarsely, not tested).

## Caveats / decisions for the user
- **Rs_int is wholly held out**, so training has 3 scenes (A, B, diner) and Rs_int measures scene+model generalization. If you want Rs_int in
  training, change `HELDOUT_NEW` in `scripts/tasks_config.py` and rerun `assemble_new.py` + `finalize_v2.py` (no re-download or depth recomputation).
- Breadth in training is real but uneven: scene B has 12 of the new tasks, but with only 3–4 recurring models (dszchb, fancyy, gjeoer, rkgjer, abzvij); the only
  genuinely new training model is the diner fridge jtqazu. Scenes A and B reuse the same fixed furniture across tasks, so tasks there are not independent object samples.
- `crop_clipped` is on 62 % of new rows and `near_occluder` on 14 % (35,955 of its 40,244 rows are label 0): exclude `near_occluder` as before.
- Held-out Rs_int is label-skewed (3,425 positives of 30,971 rows; task 83: 462 of 12,231): report balanced accuracy / AUROC per task.
- Only category/model recipe from `../data` is used for crops (oracle simulator boxes). Real deployment still needs a detector.
- Task-name labels come from the BDDL matrix (`../../bddl_predicate_coverage/results/task_predicate_matrix.csv`, row index = task id; verified on 9 tasks).

## Rebuild
```
cd verifier_v2/data_open_v2
bash scripts/fetch_all_new.sh 6                     # pinned downloads (idempotent), ~18 GB
bash scripts/run_extract.sh 8                       # states/*.npz (138 episodes)
# joint limits for new models: scripts/read_usd_open_meta.py (see logs/usd_new_*.log), axes for prismatic models: evidence/usd_axes_prismatic_*.json
sbatch run_tasks.sbatch                             # candidates + depth QC, 22 array jobs (≈1 min per episode per process)
./run_py.sh scripts/assemble_new.py && ./run_py.sh scripts/finalize_v2.py
./run_py.sh scripts/contact_sheets.py evidence/contact_sheets && ./run_py.sh scripts/make_manifest.py
```
`run_py.sh` = container python (`behavior.sif`, `PYTHONNOUSERSITE=1`) with `verifier_v2/` bound read-only.
