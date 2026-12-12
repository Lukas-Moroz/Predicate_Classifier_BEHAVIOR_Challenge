# rollout_eval: logged π0.5 shadow-mode rollouts -> verifier inputs and labels -> scores against simulator truth

Created 2026-12-01 by Claude Code (research/evidence audit role). Writes only inside this folder. Nothing committed, no job submitted.
**Everything reported from these tables is EXPLORATORY.** PROTOCOL_V3: only predicates that pass the "visually verified" LOTO rule go into
rollout experiments; v3_joint `selection.json` (2026-12-01) says none of inside / open / toggled_on passes (open: +0.108 vs elapsed but 3/5 folds, 4 needed;
inside: -0.038, 4/6 folds; toggled_on: -0.107, 1/3 folds). The scorer prints this banner and the per-predicate verdicts in every summary.

## 1. What is here
| file | role |
|---|---|
| `build_tables.py`, `rolllib.py` | logged rollout -> `samples.parquet` (+ `samples_extra.parquet`, `episodes.parquet`, `manifest.json`), oracle crops |
| `contact_sheet.py`, `crops_qc/` | visual QC sheets (crop + full frame with box + label/flags) |
| `vis_summary.py` | geometric visibility report (`tables/oracle_v1/visibility.txt`) |
| `extract_features_jpeg.py`, `run_extract.sh`, `extract.sbatch` | SigLIP features from JPEG frames (GPU job), same preprocessing as `model/extract_features.py` |
| `detect_jpeg.py`, `make_detector_table.py`, `run_detector.sh`, `detect.sbatch` | detector-crop variant via the grounding code (GPU job) |
| `fit_head.py`, `heads/` | v3_joint winner `A_mlp256_do0.5_wd0.01_ep20` fitted on the full non-held-out pool (88,631 rows; 3 threads; 127 s) |
| `score_rollouts.py` | per episode/atom metrics, latch (imports `v3_joint/loto_v3.latch`), detection delay |
| `verify_parity.py`, `pyrun.sh` | CPU parity check; container runner (encoder SIF + overlay, as v3_joint/run.sh) |
| `tables/oracle_v1` | built from the 9 DONE episodes present at 2026-12-01 01:20 UTC: 32,100 rows |
| `SUBMIT.md` | exact commands |

## 2. Table contract (`tables/oracle_v1/samples.parquet`)
Standard schema of `../README.md` (all REQUIRED columns), plus `image_path` (also in the sidecar). Deliberate deviations:
- Pixels are **JPEGs** (head cam 720x720, q90): `image_path` = absolute path; `video_path = ""`; `frame` = env step t (1, every 3rd step, last step).
  `model/extract_features.py` (mp4 only) and `model/common.load_samples` (rejects split `rollout`) cannot read this table; use `extract_features_jpeg.py`.
- `split='rollout'`. `episode_id = 1_000_000 + crc32("run/episode") % 1_000_000` (stable when runs are added; unique, asserted). `episodes.parquet` maps it to run, instance id, success, steps.
- `label` = logged simulator truth at the same step as the frame (1/0; null atoms -> -1, never 0; none occur so far). Not-visible rows **keep** their truth label and the flag `not_visible`.
- `t_seconds = t/30` (baseline only), `phase_name = ""`. `scene = house_double_floor_lower` for all three tasks (task folders under `scene_test/public`; task 25's scene also in `data/scripts/common.TASKS`).
- Atoms emitted: `toggled_on(radio)`; `inside(can_of_soda_i, trash_can)` x3; for the task-25 pilot `open(fridge)` and `inside(tupperware_i, fridge)` x2. The food-in-tupperware atoms are not emitted (no training data for them).
- Queries follow the training tables: "the radio is turned on", "the can of soda is inside the trash can", "the fridge is open", "the tupperware is inside the fridge".
- Flags (`|`): `not_visible` (crop = full frame, `crop_source='full_frame'`), `crop_clipped`, `container_closed_label1` (inside=1 with an unopened articulated container, as `build_inside.py`), `pose_unknown`, `state_unknown`.
- Sidecar: run, episode, instance_id, step, atom_key, `geometric_visible`, raw projected boxes/depths, `truth_sim`, `episode_done`.

### What the verifier trained on (by task)
| rollout task | atom | verifier training data |
|---|---|---|
| 0 turning_on_radio (instances 306, 308, 310, 305) | toggled_on(radio) | **trained task**: TOGGLED_ON pool tasks {0, 70, 77}, task 0 = radio demos; rollout instances/viewpoints are new (held-out toggled_on task is 89) |
| 1 picking_up_trash | inside(can_of_soda, trash_can) | **never seen**: INSIDE pool tasks {50, 54, 62, 67, 70, 91}, held-out 85; task 1 and these categories absent |
| 25 clearing_food_from_table_into_fridge | open(fridge) | **trained OPEN task** (25 in the OPEN pool; held-out OPEN task is 11); new instance 301 |
| 25 | inside(tupperware, fridge) | task 25 is not in INSIDE data; tupperware+fridge appears in task 67 only |
The head used by default was fit on the full non-held-out pool of all three predicates (tasks above), so no rollout frame was in its training data.

## 3. Crops and visibility (oracle, `crop_source='sim_projected'`)
Projection: logged `cam.head.view` (USD row-vector world->camera, OpenGL; `p_gl = [p,1] @ V`), optical = `diag(1,-1,-1)`, K = logged `cameras.head.K` (306/306/360/360).
Single objects (radio, fridge): closed-state **oriented** box from asset `misc/metadata.json`, centre `+scale*base_link_offset` (corrected sign; independently confirmed
here: trash-can world AABB centre z = pos z + 0.0046 = pos z + base_link_offset z), 2 cm pad, near-plane clip, 25 % crop pad (`data/scripts/common.crop_from_raw`),
pose = logged obj_pose. Inside pairs: union of the two **logged world AABBs** (`data_relational/build_inside.py` used USD mesh bounds, not available here: approximation).
Visibility = **geometric only** (no depth is logged): box exists, depth in (0.2, 8) m, clipped side >= 12 px (single) or item >= 8 / container >= 20 px (pair), and
in-frame fraction >= 0.3 or >= 25 % of the image. An arm in front of the object, or an object inside a closed container, is NOT detected as occluded (except the closed-container rule for label 1).

| task / atom | rows | geometrically visible | note |
|---|---|---|---|
| 0 radio (7 episodes) | 4,587 | 4,139 (90 %) | per-episode 79-99 %; clipped 1-64 % of frames (radio close to the camera, e.g. 310 sel2: 64 %) |
| 1 inside(can, trash can) (1 episode, 309) | 7,905 | 6,239 (79 %) | cans 88/87/61 % |
| 25 open(fridge) | 6,536 | 195 (**3 %**) | the policy rarely looks at the fridge |
| 25 inside(tupperware, fridge) | 13,072 | 752 (**5.8 %**) | |
Visually checked (QC sheets read): radio 306 (12 frames) / 305 (16) / 308 sel2 (8): every visible crop contains the whole radio, boxes align, off-frame cases are correctly `not_visible`;
trash 309 (16 frames with a can in hand): ashcan crop correct; task-25 fridge/tupperware sheet (12 frames): boxes plausible, tupperware union crops often the full frame (the `task25_tupp73_vis_even.jpg` sheet was generated but not read).
Not checkable by eye: whether the small can itself is inside the union crop when carried (low contrast in several frames), arm occlusion of the radio. `crops_qc/` has the sheets.

## 4. Data facts that limit what can be concluded (verified from the logs)
- **Radio positives are 5 frames total.** Radio episodes terminate at success: the only truth-1 frame of each successful episode is the terminating step. Frames before and
  after the flip look identical in the crops (finger on the button; `crops_qc/radio308s2_last.jpg`), so a positive verifier output there is not evidence of seeing the radio turn on.
  Failed episodes: 305 (sel1) and 310 (sel2) are all-negative (1,076 frames each): pure false-alarm tests. Not yet DONE (skipped): radio sel2/305.
- **No INSIDE positive exists** in the finished trash episode (309: q=0; the policy carried the trash can itself: `held = {left: can_of_soda_113, right: trash_can_116}` for much of the episode).
  `picking_up_trash_308_0` is still running (4,000 steps logged, no truth change yet). So can-going-in delay cannot be measured with the present logs.
- **Task-25 pilot has no positive** (all 7 atoms 0 for 19,603 steps) and the fridge is in view in 3 % of frames: a false-alarm test with ~195 fridge / 752 pair frames.
- Domain shift: rollout frames are raw renders saved as JPEG q90; training frames are H.264 mp4 decodes. Re-encoding a training frame to JPEG q90 changed the SigLIP embedding
  by cosine 0.94-0.98 (`verify_parity.py`, double compression, so an upper bound on the shift).

## 5. Scoring (`score_rollouts.py`)
Per (episode, atom): visible-frame accuracy / balanced accuracy (n/a if one class absent) / TPR / FPR / AUROC, FP count, longest consecutive-FP run, and for positive frames the
fraction of negative frames scoring above them; latch (k:delta, default 3:0.5 = v3_joint INSIDE global choice, plus 1:0 and 5:0.5; **not tuned** for toggled_on/open) per-frame accuracy over ALL labelled
frames incl. not_visible, FP frame rate, `false_completion` (latch on in an episode whose truth is never on), first-on step; detection delay (frames of 3 env steps, and steps) for every truth
off->on / on->off transition, per-frame and latch, with `ALREADY in new state before` marking non-detections; pooled per (task, predicate) table with the training status above.
Thresholds: per-predicate pooled-LOTO-OOF logit thresholds from `v3_joint/selection.json` (inside -0.430, open -5.617, toggled_on -11.835). Note toggled_on's -11.8 is so permissive that the
head calls nearly every frame "on" (see the CPU test below), so for radio the threshold-free columns (AUROC, positive-frame rank) are the informative ones.
Heads: `--head ckpt.pt` (v3_joint format, input A) or `--head-callable file.py:fn` returning `(logits, thresholds)`. Feature rows absent (not extracted) count as not_visible.
Not implemented: elapsed-time / phase baselines on rollouts, per-frame results for the wrist cameras (head only, like the training data).

## 6. Verification done (CPU, this node)
- Projection: radio boxes overlaid on 4 frames (oriented box vs logged AABB agree); 6 contact sheets read.
- `verify_parity.py`: extraction code vs cached TOGGLED_ON training features on 5 rows, max |diff| 8.7e-6, cosine >= 0.9999998 (same model/preprocessing).
- `extract_features_jpeg.py` CPU run on 24 / 96 / 8 rows; `run_extract.sh` end-to-end on CPU (DEVICE=cpu SUBSET=8).
- `fit_head.py` full run (88,631 rows, 24,954 positives, final train loss 0.1195) -> `heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt`.
- `score_rollouts.py` on a 120-row tail table (`tables/cpu_test_tail`, 96 rows with features: radio 305/306 and trash 309 last 24 frames): runs, all tables render. These are **plumbing numbers only**
  (the verifier called every visible radio frame "on" with the permissive -11.8 threshold; AUROC 0.85 on 1 positive; not a result).
- Detector path on CPU (`run_detector.sh`, 4 frames, 14.6 s/frame): cache + `tables/detector_cpu_test` built, crops differ from the oracle's as expected.
Unverified: any GPU run (extraction speed, CUDA smoke in `run_extract.sh`, detector throughput), `sbatch` scripts themselves, scores on the full tables (need step 1 of SUBMIT.md).
CPU test artifacts: `tables/cpu_test_tail`, `tables/detector_cpu_test`, `detections/cpu_test_tail`, `features/*_sub*`, `features/af47f302af934f0e_vis`, `scores/cpu_test_tail*`, `logs/runs/cpu_*` (kept, safe to ignore).
