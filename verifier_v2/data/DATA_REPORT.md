# verifier_v2 / data — multi-task OPEN dataset

Built 2026-11-30 by Claude Code on a CPU-only KOA node. No simulator was launched and no GPU was used. Labels come from
recorded simulator state in the public BEHAVIOR-1K 2026 challenge raw HDF5. Nothing outside `verifier_v2/data/` was
modified; `../../predicate_training_pilot/` was only read, and its code was copied and generalized. Nothing was committed.

## How to use (read this first)

- `samples.parquet` has exactly the README columns. One row is one (published head-RGB frame, object, query).
- **`frame` is the 0-based frame index inside the mp4 at `video_path`, not the episode-relative index.** Each mp4
  holds several episodes. Decode `video_path` and take frame `frame` (30 Hz, constant PTS step, PTS·time_base·30 = index).
  The episode-relative index is `samples_extra.parquet:frame_in_episode`, and `t_seconds = frame_in_episode / 30`.
- `video_path` is absolute. Task 0008 rows point into `predicate_training_pilot/data/demos` (reused, not re-downloaded).
- Crops: `crop_*` are native 720×720 pixel boxes, `crop_source = "sim_projected"` for every row. These are **oracle /
  upper-bound** localizations: the simulator object pose plus the camera pose. No `full_frame` rows were needed.
- `label`: 1 = open, 0 = closed, −1 = uncertain. The −1 rules are in §4. `−1` is never folded into 0.
- `flags`: a comma-separated QC list (§4). `""` means clean. The recommended primary training/eval set is `label != -1`.
  Report `flags == ""` and flagged rows separately.
- `t_seconds` and `phase_name` (the annotated skill at that frame, e.g. `open door`) are **for baselines only**.
- The sidecar `samples_extra.parquet` is keyed by `sample_id`. It holds provenance and QC: `role` (target/distractor),
  raw state row, `open_frac`, the unpadded projected box `raw_*`, depth QC fractions, `model`, and more.


## 1. Tasks (6 tasks, 2 scenes, 3 categories, 50 episodes)

| task | name | scene | episodes (published idx) | OPEN target(s), from annotated open/close skills → BDDL instance | split role |
|---|---|---|---|---|---|
| 0008 | rearranging_kitchen_furniture | house_double_floor_lower (A) | 1600–1609 (10, pilot data reused) | `top_cabinet_tynnnw_1` (cabinet, 2 revolute doors 0–110°) | train/val/test_episode (pilot v1 split) |
| 0002 | putting_away_Halloween_decorations | A | 400–407 | `bottom_cabinet_rhdbzv_0` (cabinet with **2 prismatic drawers**, 0–0.297 m; opened and closed twice per episode) | train/val/test_episode |
| 0025 | clearing_food_from_table_into_fridge | A | 5000–5007 | `fridge_petcxr_0` (fridge, 2 revolute doors 0–135°) | train/val/test_episode |
| 0070 | thawing_frozen_food | A | 14000–14007 | `fridge_petcxr_0` + `microwave_hjjxmi_0` (1 revolute door, 0–90°) | train/val/test_episode |
| 0067 | boxing_food_after_dinner | house_single_floor (B) | 13400–13407 | `fridge_dszchb_0` (1 door, 0–120°) + `bottom_cabinet_no_top_rkgjer_0` (4 doors, 0–90°) | train/val/test_episode |
| 0011 | putting_dishes_away_after_cleaning | B | 2200–2207 | `top_cabinet_lkxmne_1` (cabinet, 2 doors 0–120°) | **test_heldout_task** |

Episodes are the first 8 of each task in published order (10 for 0008). Each one has head RGB, annotations,
robot2cam poses, raw HDF5 and head depth (depth is used only for QC).

Why these tasks:
- All six have explicit `open …` / `close …` skills in the annotations. Their BDDL goals contain `(not (open …))` on
  the same object category (bddl_predicate_coverage).
- 0008 is the pilot (reused). 0067 is the requested fridge task (research_gap_audit). 0011 is a cabinet task in the
  *other* scene with a cabinet model never used anywhere else. 0025 and 0070 add a second fridge model and the
  microwave category. 0002 adds prismatic drawers.
- Two scenes, 3 dataset categories (cabinet, fridge, microwave), and 10 asset models.

**Distractors.** In each frame we query every other articulated fridge/cabinet/microwave in the scene whose state is
known and whose box is visible (`role = distractor` in the sidecar). In these demos the distractors are always
closed: no distractor ever crossed the threshold (`evidence/episode_label_log.jsonl`). They are labeled with the same
rule, not assumed closed.

**Held-out task.** 0011 is held out (`test_heldout_task`, all 8 episodes). Cabinets are in training (tynnnw, rhdbzv,
rkgjer, …). To make the held-out target a novel *model*, **every `lkxmne` row was removed from the other tasks**
(lkxmne cabinets are visible as distractors in 0067).
- Caveat: the held-out task shares scene B with 0067. Its distractor instances `fridge_dszchb_0`,
  `bottom_cabinet_no_top_rkgjer_0`/`gjeoer_0`, `bottom_cabinet_fancyy_0` and `microwave_abzvij_0` appear in training.
  dszchb and rkgjer are even 0067 targets, shown open. Report held-out metrics for `args` starting with
  `top_cabinet_lkxmne` (novel model) separately from the seen-instance distractors. Sidecar `model` makes this easy.
- **Novel-category hold-out:** possible only for `microwave` (abzvij in B, hjjxmi in A), by holding out task 0070 and
  dropping all microwave rows from the other tasks. It is not implemented as a split. It is a filter on
  `object_category`/`task_id`. Fridge cannot be held out as a category while 0067/0025 are in training.

## 2. Labels (offline OmniGibson Open rule on recorded joint state)

- **State extraction** (`scripts/extract_states.py`, copied from the pilot): registry flat state
  `[uuid, is_asleep, pos, quat, linvel, angvel, joint_pos[n], …]`.
  - The last-numbered `demo_*` group is used.
  - The dump filter (awake objects only) is handled with **carry-forward** of the last serialized row.
  - Every uuid hit is structurally checked (asleep ∈ {0,1}, unit quaternion, fixed furniture within 5 cm of its initial position).
- **Rule** (`object_states/open_state.py`, 3.9.2; pilot DESIGN_AUDIT §1):
  - Relevant joints are the USD `customData.metadata.openable_joint_ids` if present (fridges, microwaves), else all joints.
  - Direction is +1 (no direction annotations). No asset uses `openable_both_sides`.
  - A joint is open iff `q > lo + 0.05·(hi−lo)`. The object is OPEN iff any relevant joint is open.
  - For every object used, the relevant joints are *all* its joints and have identical limits, so the unverifiable
    USD-order vs PhysX-DOF-order question does not affect labels.
  - Prismatic limits are scaled by object scale (rhdbzv scale ≈ 0.99991, uniform).
- **Limits** (`scripts/read_usd_open_meta.py`, `evidence/usd_open_meta_local3.9.0.json`, `evidence/limits_table.json`):
  - Read from the encrypted USD (decrypted in a tempdir) of local assets 3.9.0.
  - They are **identical (<1e-3°) in archived 3.7.2rc1** for all 8 models fetched (`evidence/usd_open_meta_3.7.2rc1.json`).
- **Exact recorded asset build matched** (md5 of the archived 3.7.2rc1 USD = the recording's `expected_file_hash`):
  - Matched for every 0067 and 0070 object (dszchb, rkgjer, gjeoer, lkxmne, abzvij, petcxr, hjjxmi, rhdbzv),
    except tynnnw in 0070 (`941669`) and fancyy.
  - Builds **not** matched to an archive: 0008 (tynnnw `1826ce`/`bb9e8a`, as in the pilot), 0002 (rhdbzv `474b07`),
    0011 (lkxmne `7d6b6d`, recorder 1.2.0-alpha) and 0025 (petcxr `d83d5b`).
  - Mitigations: limits agree across all archived versions. Saturation confirms them where joints reach the stop
    (rhdbzv drawers 0.297 m in 0002; tynnnw 1.92 rad in 0008; rkgjer/hjjxmi 1.571 rad).
  - A ±20 % upper-limit change flips only the `limit_sensitive` rows (584, the same rows as `near_threshold_strict`).
- **Frame ↔ state offset:** published frame f shows raw row **f−2**. Re-validated on new data
  (`scripts/check_offset.py`, `evidence/offset_check_task*.jsonl`, 1–2 episodes per new task, 8 episodes in total):
  - Whole-image change vs base ego-motion peaks at −2 in **8/8** episodes.
  - Target-ROI change vs joint motion peaks at −2 for **every target in every checked episode** (fridges, cabinets,
    microwave, drawers).
  - Peaks are shallow (−2 vs −1 differ by 0.005–0.03 in correlation), as in the pilot. No task disagreed, so f−2 is
    used everywhere.
  - (The ROI for this check was computed before the bbox-sign fix below. It was shifted ~10–17 cm, which does not
    affect a motion-correlation peak.)
- **−1 rules:**
  - `offset_ambiguous`: the label differs anywhere in rows f−3…f−1.
  - `near_threshold_strict`: the most-open relevant joint is within ±1 % of range of the 5 % threshold.
- **Other flags (label kept):**
  - `near_threshold` (±2 %)
  - `transition_window` (≤3 rows from a flip)
  - `limit_sensitive`
  - `crop_clipped` (<60 % of the projected box inside the image, including close-ups)
  - `partly_occluded` (>20 % of box rays see something ≥0.8 m in front)
  - `near_occluder` (>50 % of box rays see *anything* in front: arm, an open door, furniture)
- **Transition QC** (`evidence/qc_transitions.csv`): 154/156 target flips fall inside the matching annotated skill (±3 frames).
  - Every episode starts and ends with all targets closed.
  - The 2 exceptions are real off-nominal physics, not label errors:
    - 0002 ep 400: a drawer re-closes at frame 8203 during `open drawer`.
    - 0070 ep 14006: the fridge door finishes closing 22 frames after `close door` ends.
  - 0070 has fridge re-openings (4 flips in 3 episodes).

## 3. Crops (simulator-projected = oracle upper bound)

- The crop box comes from the 8 corners of the closed-state object AABB from `misc/metadata.json` (`bbox_size`,
  `base_link_offset`, ×scale, +2 cm).
  - The corners are placed with the recorded object pose and robot base pose at row f−2 (root ∘ virtual base joints
    0:6) and the `robot2cam` extrinsic at frame f, then projected with fx=fy=306, cx=cy=360.
  - Near-plane clipping, then **pilot crop rule**: pad 25 % of the longest side (≥8 px) and clip to 720².
  - The box is fixed (closed geometry), so crop coordinates do not encode the joint angle.
- **Bbox sign finding (verified):** the bbox centre is **+scale·base_link_offset** in the base frame.
  - Depth agreement on closed rows: median consistent fraction 0.98 for tynnnw with +1 vs 0.00 with −1
    (`evidence/bbox_offset_sign_check.txt`).
  - The pilot's `build_dataset.bbox_corners_world` (its frustum-visibility proxy) uses −1. Its boxes are therefore
    shifted by 2·offset (~17 cm for tynnnw). Its siglip_open_v1 crops use USD link boxes and are unaffected.
    The pilot was not modified.
- **Visibility.** A row exists only if:
  - the clipped box is ≥40 px per side;
  - (≥30 % of the projected box is in the image, **or** the clipped box covers ≥25 % of the image);
  - the box centre depth is 0.2–8 m;
  - the depth check passes: ≥10 rays hit the box and ≤50 % see something ≥0.8 m in front (wall or other furniture).
    This test is label-symmetric because an open door protrudes less than about 0.8 m.
  - The close-up clause was added after the first build: requiring ≥30 % in-image silently excluded close-up views of
    open fridges and cabinets (0025 ep 5006 had *zero* open rows). It added 26,558 rows, most of them open targets.
  - The depth filter removed 2,194 rows. All were closed, and 2,144 of them were distractors (mostly through walls,
    0002/0011).
- **Calibration** (depth, `samples_extra.frac_consistent`): the median over all closed rows is 0.85. A single AABB is a
  coarse model for multi-part furniture: fancyy ~0.3 (oven unit in front), dszchb ~0.5.
- **Visual check** (I viewed the sheets): `evidence/contact_sheets/contact_task{0002,0008,0011,0025,0067,0070}.jpg`.
  - Each sheet has 24 tiles: full frame with box (green = projected object box, yellow = crop) plus the crop, for
    target open, target closed, distractor and one transition sequence.
  - Boxes land on the right object in all sheets I inspected (0002, 0011, 0067, 0070, plus probe sheets for 0008/0025).
    Open drawers, the open cabinet interior, the fridge interior and the microwave door are visible when label = 1.
  - The sheets were rendered before the `near_occluder` flag was added, so their flag text lacks it.
- **Known crop failure mode:** a closed object hidden behind something *near* it is not removed. Example: in 0070,
  the microwave sits behind the open fridge door, and the crop shows fridge shelves with label 0.
  These rows carry `near_occluder` (6,122 rows; 5,784 of them label 0, mostly distractors). **Exclude
  `near_occluder` from training and primary evaluation.**

## 4. Sampling

- The base stride is 9 published frames (3.33 Hz).
- Within ±45 frames (±1.5 s) of every target OPEN flip, every 2nd frame is sampled (15 Hz). 12 % of rows are in dense windows.
- All visible objects are emitted for every sampled frame.
- `query_text`: "the cabinet is open" / "the fridge is open" / "the microwave is open".
  - Top cabinets, bottom cabinets and the rhdbzv drawer cabinet are all BDDL `cabinet.n.01`, hence "cabinet".
  - The fine category and model are in the sidecar (`registry_category`, `model`).

## 5. Splits (whole episodes; seeded, `scripts/assemble.py`)

| task | train | val | test_episode | test_heldout_task |
|---|---|---|---|---|
| 0008 | 1600,1601,1603,1605,1606,1609 | 1604 | 1602,1607,1608 (pilot v1) | – |
| 0002 | 400–404, 407 | 406 | 405 | – |
| 0025 | 5000,5001,5003,5004,5005,5007 | 5006 | 5002 | – |
| 0067 | 13400,13401,13404–13407 | 13402 | 13403 | – |
| 0070 | 14001,14002,14004–14007 | 14003 | 14000 | – |
| 0011 | – | – | – | 2200–2207 |

## 6. Counts

All rows (94,753):

| split | −1 | 0 | 1 | all |
|---|---:|---:|---:|---:|
| train | 416 | 34,490 | 16,524 | 51,430 |
| val | 57 | 4,627 | 2,685 | 7,369 |
| test_episode | 53 | 8,261 | 3,927 | 12,241 |
| test_heldout_task | 65 | 18,604 | 5,044 | 23,713 |
| all | 591 | 65,982 | 28,180 | 94,753 |

Clean rows (`flags == ""`, 38,082; dominated by excluding `crop_clipped`, which removes most close-ups):

| split | 0 | 1 | all |
|---|---:|---:|---:|
| train | 16,467 | 5,852 | 22,319 |
| val | 2,162 | 1,025 | 3,187 |
| test_episode | 3,953 | 1,131 | 5,084 |
| test_heldout_task | 5,614 | 1,878 | 7,492 |

Recommended training filter: `label != -1` and `near_occluder` not in flags. Keep `crop_clipped` rows, since they are
the close-ups.

By split × category (−1 / 0 / 1):

| split | cabinet | fridge | microwave |
|---|---|---|---|
| train | 151 / 20,529 / 9,084 | 245 / 8,113 / 6,420 | 20 / 5,848 / 1,020 |
| val | 26 / 2,830 / 1,662 | 28 / 1,077 / 815 | 3 / 720 / 208 |
| test_episode | 29 / 4,782 / 2,528 | 22 / 1,933 / 1,165 | 2 / 1,546 / 234 |
| test_heldout_task | 65 / 14,894 / 5,044 | 0 / 1,576 / 0 | 0 / 2,134 / 0 |

By task × role (−1 / 0 / 1):

| task | target | distractor (always 0) |
|---|---|---|
| 0002 | 81 / 2,858 / 5,629 | 6,215 |
| 0008 | 90 / 1,406 / 6,065 | 5,802 |
| 0011 | 65 / 1,014 / 5,044 | 17,590 |
| 0025 | 66 / 3,067 / 3,169 | 10,683 |
| 0067 | 106 / 5,701 / 2,837 | 3,169 |
| 0070 | 183 / 7,740 / 5,436 | 737 |

Held-out task by model:

| model | role | −1 / 0 / 1 |
|---|---|---|
| lkxmne (novel) | target | 65 / 1,014 / 5,044 |
| lkxmne (novel) | distractor | 0 / 4,211 / 0 |
| gjeoer, rkgjer, fancyy, dszchb, abzvij (seen in training) | distractor | 0 / 13,379 / 0 (gjeoer 6,517; abzvij 2,134; rkgjer 1,966; dszchb 1,576; fancyy 1,186) |

Exact per-key numbers: `evidence/assemble_summary.json`.

## 7. What is oracle, verified, or assumed

- **Oracle / upper bound:** the crop localization (simulator object and robot pose plus camera pose) and the query
  grounding (which instance is asked about). The model sees only the RGB crop and the text.
- **Verified here:**
  - Limits from USD, equal across 3.7.2rc1 and 3.9.0, with exact asset-build matches for 0067/0070.
  - The f−2 offset on every new task.
  - Flips inside annotated skills (154/156; both exceptions explained).
  - The bbox sign (depth).
  - Projection, checked visually and by depth.
  - The `frame` → mp4 index mapping (the contact sheets decode via PTS, the same convention as `frame`).
- **Assumed:**
  - Limits for unmatched builds (0008, 0002, 0011, 0025) equal the archived ones; covered by `limit_sensitive`.
  - USD joint order equals DOF order. This is irrelevant here because all joints are relevant and share limits.
  - R1Pro base-pose composition (pilot assumption; consistent with all overlays and depth).
  - Depth video aligned like RGB.
- **Not done:**
  - No simulator cross-check of labels with `evaluate_bddl_predicate`. As in the pilot, this is the offline rule.
  - Labels are the instantaneous BDDL OR (no per-door targets).

## 8. Known limitations

- **Phase confound persists for targets.** Pilot DESIGN_AUDIT found that elapsed time alone reaches balanced accuracy
  0.90. Distractors (always closed, 44 k rows) are the main counter-signal. Report target-only and distractor-only
  metrics, plus phase baselines from `t_seconds`/`phase_name`.
- Demos are successful and monotone: open, then close. There are no failed opens, except the two off-nominal events above.
- Distractors are never open, so "open" is only ever seen on objects being manipulated, with the arm usually nearby.
  A model could learn "arm nearby ⇒ open". Compare `near_occluder`/arm-heavy slices.
- There are 2 scenes. The held-out task shares its scene and several instances with 0067 (see §1).
- The single-AABB occlusion check does not resolve thin or near occluders (see `near_occluder`).
- The threshold (5 % ≈ 4.5–6.75° or 1.5 cm) is often below visual resolution. Use the −1 and threshold flags.
- `work/old_sign_minus/` and `work/depth_v1/` are superseded intermediates, kept for provenance. They are not inputs to
  `samples.parquet` (v1 depth rows were carried by key via `scripts/carry_depth.py`, with an identity check on the boxes).

## 9. Files

- `samples.parquet` and `samples_extra.parquet` (sidecar).
- `manifest.json`: 178 downloaded files (6.8 GB; pinned revisions demos `4f50b447…`, rawdata `f9d29011…`,
  zipped-datasets `9f0d57d4…`), the 27 reused pilot files and the outputs, each with sha256.
- `evidence/`:
  - limits: `usd_open_meta_*.json`, `limits_table.json`
  - offsets: `offset_check_task*.jsonl`
  - transitions: `qc_transitions.csv`, `episode_label_log.jsonl`
  - `bbox_offset_sign_check.txt`, `assemble_summary.json`, `contact_sheets/`
- `logs/`: execution logs.
- `states/`: per-episode extracted state npz.
- `raw/`: downloads.

## 10. Rebuild

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/data
bash scripts/run_all.sh        # downloads (idempotent) → USD limits → state extraction → offset/QC → candidates → depth QC → assemble → sheets → manifest
```
Individual stages (container python = `apptainer exec --env PYTHONNOUSERSITE=1 /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif /opt/conda/envs/behavior/bin/python`):
`scripts/build_candidates.py work/candidates.parquet`, `bash scripts/run_depth.sh`, `scripts/assemble.py`,
`scripts/contact_sheets.py evidence/contact_sheets`, `scripts/make_manifest.py`.
Runtime on this node: extraction ~10 min, candidates ~2 min, depth QC ~35 min (12 processes).
