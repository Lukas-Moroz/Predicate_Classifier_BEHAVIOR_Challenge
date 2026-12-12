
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
