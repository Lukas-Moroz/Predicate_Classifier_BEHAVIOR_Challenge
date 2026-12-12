# OPEN predicate pilot: data feasibility and dataset (task-0008)

Vertical slice of the predicate-classifier project. Simulator-state OPEN labels are joined to the published
head-camera RGB of existing BEHAVIOR-1K 2026 demonstrations. No new rollouts, no simulator launch, no GPU.
Earlier audits in `predicate_classifier/*` are unchanged. Reproduce with `bash scripts/run_pipeline.sh`.
Status: **dataset ready, no model trained yet.**

## Data

| Item | Value |
|---|---|
| Task | `rearranging_kitchen_furniture` (task-0008). Goal: toaster, food processor and French press `inside` one cabinet, cabinet `not open` |
| Episodes | 1600–1609 (raw 80010–80090, 80110), task instances 1–9 and 11: every episode in head-RGB `chunk-008/file-000.mp4` |
| Sources | `2026-challenge-rawdata@f9d29011`, `2026-challenge-demos@4f50b447`. Raw SHA-256 matches the validated inventory for all 10 |
| Recorders | OmniGibson 1.2.0-alpha (80040, 80050, 80080, 80110) and 3.7.0-alpha (others); 4 distinct recorder SHAs |
| Observation | `observation.rgb.zed_link_camera_0` (head, 720², HEVC), every 3rd frame (10 Hz), resized to 128² `INTER_AREA` |
| Target | `open_target` = Open(`top_cabinet_tynnnw_1`), the cabinet used in all 10 episodes. `top_cabinet_tynnnw_0` never opens; kept as `open_other` |
| Size | 34,116 frames; 87.4% open |
| Splits (whole episodes) | train 1600, 1601, 1603, 1605, 1606, 1609 (20,914) · val 1604 (3,470) · test 1602, 1607, 1608 (9,732). Test mixes both recorder versions |

Outputs:
- `data/dataset/frames_<raw>.npy`
- `data/dataset/index_qc.parquet`: per-frame labels, provenance and flags
- `data/dataset/manifest.json`: normalization, majority baselines, evaluation slices
- `scripts/pilot_dataset.py`: loader

`data/dataset/index.parquet` is the pre-QC build output. Its `open_target` uses the proprio mapping (f−1); use `index_qc.parquet` for training.

## How labels are produced (offline, from recorded simulator state)

1. **Raw state layout.** `[n_objs, (uuid, state)…]`, with object state = `is_asleep, pos3, ori4, linvel3, angvel3, joint_pos[n], joint_vel[n], non-kinematic…` (`registry_utils.serialize`, `EntityPrim.serialize`).
   - The cabinet layout was checked against the scene file's initial state at row 0.
   - Every UUID hit is checked structurally: is_asleep ∈ {0,1}, unit quaternion, fixed position. There were 0 rejected hits.
2. **Dump filter.** The recorder writes an object only when it is awake or its state changed (`hdf5_data_wrapper.enable_dump_filters`, `usd_object.is_active`).
   - An object missing from a row was asleep, so static. The replay loader also skips it.
   - The last recorded value is carried forward; columns `target_serialized_this_row` and `target_last_serialized_row` record this.
3. **Demo group.** The last-numbered `demo_*` group is used, as in `replay_obs.py`. 80030 has two groups; `demo_1` is used.
4. **Rule.** OmniGibson 3.9.2 `open_state.py`. `tynnnw` has no `openable_joint_ids`, so all joints count, direction +1, threshold `lower + 0.05·(upper − lower)`, and the cabinet is open if either door is open.
   - Limits come from the asset USD (decrypted to a temporary file, read with Isaac Sim's bundled `pxr`): both doors revolute, 0–110°, i.e. 0–1.9199 rad.

## Verified

| Claim | Evidence |
|---|---|
| OPEN timeline agrees with annotations: each episode has exactly 2 flips (closed→open, open→closed), all 20 inside the matching annotated `open door` / `close door` windows (±3 frames); every episode ends closed, as the goal requires | `evidence/label_qc_per_episode.csv` |
| Joint index 0 = left door, 1 = right door (each opens during the annotated left/right `open door` segment) | episode 1600 timeline |
| Video frame count (102,338) equals the sum of the 10 episodes' published lengths; constant frame timestamps (pts step 512) | `build_dataset.py` asserts |
| Published frame *i*'s proprio matches raw row *i−1* in 10/10 episodes (RMSE ≈ 0.002 rad vs 0.004–0.005 at neighbouring offsets) | `evidence/alignment_proprio.jsonl` |
| Published frame *i*'s **image** best matches raw row *i−2* in 10/10 episodes, by two independent signals: cabinet-region pixel change vs door-joint motion, and whole-image change vs base motion (corr 0.59–0.84) | `evidence/alignment_visual_{cabinet,base}.jsonl` |
| The f−1 and f−2 mappings disagree on 9 of 34,116 frames (all flagged) | `index_qc.parquet` |
| Projected cabinet box lands on the wall cabinet; the door is visibly ajar or open after the flip and shut after the close | `evidence/visibility_overlays_ep1600.jpg`, `evidence/transition_overlays_ep{1602,1607,1608}.jpg` |
| Joint limits are identical (0–110°) in archived assets 3.7.2rc1 and 3.9.0rc5 and in local 3.9.0. Recorded doors reach exactly 1.9199 rad and stop there (episodes 1602, 1606, 1608) | `evidence/usd_joints_*.json`, `label_qc_per_episode.csv` |

## Assumptions and remaining uncertainty

- **Exact recorded asset not found.** The recordings' `expected_file_hash` (`1826ce…`, `bb9e8a…`) matches no archive available to us. The limit is bounded instead:
  - archived versions agree;
  - doors saturate at 110°;
  - ±20% on the limit changes 51 frames, flagged as `label_limit_sensitive`.
- **Offline rule, not a simulator call.** Labels were not cross-checked by GPU replay with `evaluate_bddl_predicate`. That check is recommended before scaling.
- **Image vs proprio lag.** The image appears to lag proprio by one frame. The ±2-frame visual correlation peaks are shallow. The f−2 mapping is used for `open_target`, and ±3 frames around each flip are flagged.
- **Base pose composition.** The robot base pose is root ∘ T(x,y,z) ∘ Rx·Ry·Rz from `joint_pos[0:6]`. This is inferred from `robot.py` (holonomic virtual joints) and validated only by the projection overlays.
- **Visibility is a frustum proxy.** It projects the target cabinet's bounding box into the head camera (intrinsics `eval_utils.CAMERA_INTRINSICS`). It does not model occlusion by the arm and does not use rendered segmentation.
- **Phase confound (important for modelling).** OPEN is closed only before the first opening and after the final closing. Mid-episode frames are always open, so a model can score well by recognizing task phase or location (`evidence/confound_check.txt`, `evidence/contact_sheet_open_closed.jpg`).
  - The primary evaluation should be the **DOOR_SKILL** slice: frames in `open door` / `close door` skills, cabinet in view, unflagged.
  - Test counts for that slice: 577 closed / 2,611 open.
- **Near-boundary frames are close to the visual limit.** A door at the threshold is about 5.7° ajar, barely visible in the head view at 128². Episodes 1604 and 1609 leave the left door resting at about 7° for hundreds of frames; these frames are flagged as `flag_near_threshold`.

## Flags (nothing is dropped)

| Flag | Count (of 34,116) |
|---|---|
| `flag_transition_window` (≤3 frames from a flip) | 46 |
| `flag_near_threshold` (most-open door within ±0.02 of the 5% threshold) | 142 |
| `flag_offset_disagree` | 9 |
| `label_limit_sensitive` | 51 |
| `flag_any` (union of the above) | 146 |
| `flag_not_in_view` | 11,656 |

`flag_not_in_view` marks frames whose label is simulator truth but not visually decidable from the head camera.

## Not done (by instruction)

- No training yet.
- No INSIDE, ONTOP, NEXTTO or grasped labels. INSIDE needs the container-volume check and ONTOP needs contacts, so either would mean reimplementing simulator geometry offline or running a GPU replay.
