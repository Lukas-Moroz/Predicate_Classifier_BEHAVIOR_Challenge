# Claude notes (temporary owner of data_relational/, 2026-11-30 → Codex returns 2026-12-01)

Rules followed: no edits to existing files, no deletions, no commits. This file is the only thing written.

## 2026-11-30 session 1 (Claude, node cn-03-33-01)

### Read
`../CODEX_NEXT.md`, `DATA_REPORT.md`, `replay_relations.sbatch`, `../RESUME.md`.

### Replay job status: NOTHING TO WATCH (verified)
- This session has no Slurm client: `sbatch`, `squeue`, `sacct`, `scontrol` are not on PATH
  (checked `which`, `find / -maxdepth 4 -name sbatch`). I can neither query nor submit jobs.
- No continuation run exists on disk. The only GPU run directory is `replay-15683679/` (08:18 start; the original
  crashed job). No `replay-<jobid>-r*` directory, no new `relational-replay-<jobid>.log`.
  The only log, `relational-replay-15683679.log`, is the old `mkdir: File exists` failure.
- `DATA_REPORT.md` gives the continuation command but it appears **not yet submitted** by the user:
  ```
  cd verifier_v2/data_relational
  sbatch replay_relations.sbatch ../data/raw/rawdata/task-0067/episode_00670010.hdf5 \
    replay-15683679/results/relations.incomplete.jsonl
  ```
- Newest `replay-cpu-*-check-*` dirs (19:23–19:33) are CPU fixtures only (`REPLAY_CPU_CHECK=1`), not GPU runs.

### State of the partial result (verified by reading the file)
`replay-15683679/results/relations.incomplete.jsonl`: 7,603 lines, last record `raw_row 3800` (`after_step: true`).
`ontop(plate_232, drop_in_sink_awvzkn_0)` is true and touching there; `ontop(plate_233, ...)` false. No `relations.jsonl`
(final) exists. The GPU continuation and a full-episode completion remain **unverified** (per DATA_REPORT.md).

### Array job: NOT written
The request was conditional on a clean completion of the replay. That has not happened (nothing has run since the
Vulkan crash), so no array script was written. Writing one now would rest on an unverified resume path.

### Next steps (for the user, or whoever has Slurm access)
1. Submit the continuation command above from a login shell.
2. Clean = `replay-<jobid>*/results/relations.jsonl` exists, raw row reaches 7195, and the log shows no Vulkan/GPU
   error. The sbatch handles restarts itself (`-r<N>` dirs, resumes from the latest incomplete file).
3. Then the array over task 67's other episodes can be written. Episode files listed in `../data/raw/rawdata/task-0067/`.
   Sbatch takes the raw hdf5 as `$1`, so `--array` + `sed -n "${SLURM_ARRAY_TASK_ID}p"` on that list is enough. Note the
   target assets are bound per-recording by hash in the sbatch; the other episodes must be checked to use the same
   tupperware / fridge / plate / sink USDs before reuse.

## 2026-11-30 session 1, update (after user's squeue output)

- User reported: job **15691821** (replay continuation) is RUNNING on gn-16-22-00; duplicate 15691828 (pending) was
  to be cancelled by the user (`scancel 15691828`; I cannot run Slurm commands). 15691820 is the INSIDE v2 feature job.
  Earlier note "continuation not submitted" was wrong: queued jobs create no files. Correction recorded.
- Run dir `replay-15691821/` exists (results/ empty at ~19:55). `relational-replay-15691821.log` shows OmniGibson started,
  scene loaded. Still **running, outcome unknown**; I have not seen it finish.
- **Asset check (verified, CPU):** ran `read_plan` from `replay_relations.py` on all 8 Task 67 recordings
  (scratch output `/tmp/claude-0/.../scratchpad/plans.tsv`; script `plan_all.py` beside it). All 8 have identical
  grounded objects, models and `expected_file_hash` (MD5): tupperware_231 mkstwr d1e5ba85…, fridge_dszchb_0 dszchb 331de568…,
  plate_232/233 amhlqh 6712ff3f…, drop_in_sink_awvzkn_0 awvzkn d33223d4…; identical recording versions (assets 3.7.2rc1,
  OmniGibson 3.8.0). So the sbatch's four hard-bound USDs apply to every episode. Steps per episode: 0010=7196, 0020=5830, 0030=5692,
  0040=6443, 0050=6639, 0070=6076, 0080=6252, 0100=6430. Not checked: actual file MD5 of bound USDs for the other episodes
  (same hashes, so the same check as 0010 applies at launch via `check_assets`).
- **DRAFT, UNVERIFIED array (new files, nothing existing modified):**
  `replay_relations_array.sbatch` (`--array=0-6%2`, wraps unchanged `replay_relations.sbatch` per episode, from row 0)
  and `task67_episodes.txt` (7 episodes, 0010 excluded). `bash -n` passes; never submitted. Open risks: 2 h limit on kill-shared
  vs. unmeasured full-episode time (pilot did rows 0–3800 in ~55 min with rendering, now physics-only); Vulkan crash may recur
  (restart logic is untested on GPU); `%2` throttle is a guess. Do not submit until 15691821 completes cleanly.
- Clean-completion check for 15691821: `replay-15691821*/results/relations.jsonl` exists, last raw row 7195, no GPU/Vulkan
  errors in `relational-replay-15691821.log`.

### 19:58 UTC check of 15691821: LOOKS UNHEALTHY (not confirmed dead)
- `relational-replay-15691821.log` last written 19:54:44 (job started ~19:53); 4 minutes silent. `replay-15691821/results/` is empty
  (no `relations.incomplete.jsonl` for the new run yet; the resume prefix is read from the old dir, so output only appears after warm-up).
- Log lines 46–68 show Isaac Sim could not create a GPU device: `carb::graphics::createInstance failed`,
  `Failed to create any GPU devices, including an attempt with compatibility mode`, `Graphics plugins not available`, and
  `omni.physx: CUDA libs are present, but no suitable CUDA GPU was found!`. `nvidia-smi` in the same log does show a Quadro RTX 5000
  (node gn-16-22-00), so the GPU is visible to the driver but Vulkan/CUDA init inside the container failed.
- Hypothesis (unverified): same Vulkan failure family as the first crash; the replay may be hung rather than progressing.
  The log may simply be buffered (-u is set, so unlikely). Decide after the job's state is seen with squeue/sacct; if it is still R with no
  new log lines for several minutes, consider `scancel 15691821` and resubmitting on a different node/GPU type.
- Array draft remains un-submitted; do NOT submit it on this evidence.

### 20:07 UTC check of 15691821: RUNNING (correction to the 19:58 "unhealthy" note)
- Log reached `Playing back episode 1, step 0/7196` at sim 00:07:20 and step 1000 at 00:11:17 (~4 min per 1000 steps, ≈30 min total).
  The GPU/Vulkan "no suitable CUDA GPU" errors still appear in the log but did not stop playback; they are present in a progressing
  run, so they are not by themselves a failure signal. My earlier "looks unhealthy" was premature: warm-up of the 3,801-row prefix takes ~6 min.
- `results/` has `relations.prefix.staging.jsonl` + `wrapper.hdf5` (prefix staging, 20:00:48); no `relations.incomplete.jsonl` / `relations.jsonl` yet.
- Background watcher started (stops on relations.jsonl, traceback, or >25 min log silence). Verification and array command follow.

### 20:32 UTC: 15691821 FINISHED; `replay-15691821/results/relations.jsonl` VERIFIED (episode 0010)
Total wall ≈ 38 min (start 19:53; warm-up of prefix ~6 min; ≈4 min/1000 steps physics-only). Log has 0 `Traceback`; the GPU/Vulkan "no suitable CUDA GPU" errors
appeared at startup but playback completed. Scratch checkers: `.../scratchpad/verify.py`, `verify2.py` (not in project).
Verified (read from the file):
- 1 header + 14,392 records = rows 0..7195 (7,196, no gaps) × {before, after}; header: demo_1, steps 7196, 3.9.2 callback schedule, same assets.
- `ontop` has no value in the `before` record by design (VALUE_CALLBACKS ontop=["after"]); every `after` record has inside/ontop(+touching flag)/nextto/touching/under for both plates. No missing values otherwise.
- **Resume prefix is exact:** all 15,204 labeled keys from `replay-15683679/.../relations.incomplete.jsonl` (rows 0–3800) are present in the new file with 0 mismatches. Rows 3800 and 3801 are contiguous.
- Transitions (after-step): `ontop(plate_232,sink)` first true row 3681, `ontop(plate_233,sink)` first true 4810 (flickers 4825/4827: 3 flips),
  `inside(tupperware_231, fridge_dszchb_0)` first true 6655 and stays true to 7195 (541 rows). `nextto(plate_232)` flips 24× (contact jitter).
- Not verified: Slurm exit code (no sacct here; log tail shows normal Kit shutdown); agreement of `inside` first-true row 6655 with the offline geometry
  label for the same episode (not cross-checked this session); fresh-from-row-0 GPU runs (array) are untested.
Array: header comment of `replay_relations_array.sbatch` updated (line 2 only). Command for the user (from a login shell):
```
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/data_relational
sbatch replay_relations_array.sbatch
```
7 tasks (indices 0–6 = episodes 0020,0030,0040,0050,0070,0080,0100), ≤2 concurrently, 2 h limit each (estimate ≈35 min). Logs: `relational-replay-<ArrayJobID>_<n>.log`, runs `replay-<jobid>/`.

## 2026-12-01 ~00:25 UTC (Claude): array replays verified; ontop/nextto/touching/under builder + PARTIAL build

### Replay runs verified (same checks as 0010: rows 0..steps-1 × before/after, no gaps, no missing values, objects ok, 0 Tracebacks)
Run → episode: 15691821→0010; 15692737→0020; 15692738→0030; 15692739-r1→0040 (resumed from 15692739; **prefix identical: 53,020 keys, 0 mismatches**);
15692741→0070; 15692742→0080; 15692735→0100. All `complete=True`. `under` is never true in any of the 8 episodes (all-false).
**Independent alignment check:** replay `inside(tupperware,fridge)` first-true raw row equals the offline-geometry first-true row (samples_extra `label_geometry`)
in all 7 episodes (6655, 5367, 5131, 5893, 5582, 5691, 5857). So replay raw_row == state row, and physics replay agrees with the offline INSIDE rule.
**Episode 0050 NOT finished:** job 15692740 was CANCELLED DUE TO PREEMPTION at 00:09:15 (kill-shared) at ~step 6040/6639 of attempt r1 (12,078 lines in
`replay-15692740-r1/results/relations.incomplete.jsonl`); no `-r2` dir yet as of 00:24 (likely requeued/pending; I cannot run squeue). The sbatch resumes from the latest incomplete file.

### New file: `build_relational.py` (new; nothing existing modified)
Variant of `build_inside.py`: same offset (−2), cadence (15-frame stride + ±30 frames/3-step around any label change, either plate, any predicate),
±5 raw-row alignment band → `offset_uncertain` → label −1, same projected union crop, same depth visibility → `not_visible` → −1, OPEN-derived splits, same schema
(`README_COLS`, schema equal to samples.parquet, verified). Labels = replay `after_step` values per plate–sink pair. Differences from INSIDE: no cavity margin
(`boundary_uncertain` n/a), no distractors, no held-out task. Sink root pose comes from the scene template (sink is not in the recording registry), as for Task 85.
Queries: "the plate is on top of / next to / touching / under the sink". Sidecar adds `label_replay`, `relations_file`.
Run: `cd data_relational; "${pyusd[@]}" build_relational.py <new_out_dir>` (pyusd array in DATA_REPORT.md; 8 min for 7 episodes on CPU).
Auto-picks the finalized `replay-*/results/relations.jsonl` per episode (inputs.sha256 gives the episode).

### Build so far: `ontop_v1_dryrun/` (7 of 8 task-67 episodes; episode 0050/13404 skipped; NOT final)
24,432 rows. sha256 samples.parquet 6193731f…, extra 16fa576f…. Split assignments match OPEN for all 7 episodes (train 13400/13405–13407 + val 13402 + test 13403, 13401).
Labels (−1/0/1): ontop 570/4264/1274; nextto 1447/2778/1883; touching 590/4089/1429; under 345/5763/0.
Caveats: (1) No held-out task (only task 67 was replayed), so these cannot test cross-task generalization. (2) `under` has no positives. (3) `nextto` flickers (many ±5-row
label changes) → 1/4 of rows −1. (4) `ontop`/`touching` labels are identical on 0-flag rows; touching is a contact flag, nearly redundant with ontop here. (5) Only plate–sink pairs; one
container/surface type. (6) The research anchor lists `ontop` as the learned vocabulary and `nextto` as exploratory/deferred; touching/under are outside it, kept because the user asked. (7) Crop contents not eyeballed (no verify_samples-style crop sheet made).
Not run: RGB decode / crop sheet; flags breakdown.
To finalize after 0050 finishes: rerun the same command into e.g. `ontop_v1/` (keep dryrun).

### 2026-12-01 00:30 UTC: waiting on episode 0050
User: array task 15692735_3 (= Slurm job 15692740, the run dirs are named by that id) was requeued after preemption and is waiting in the queue; resumes automatically; do not resubmit.
Expected new dir: `replay-15692740-r2` (not present at 00:29). Watcher started (10 min cap). On completion: verify (verify3.py with resume = `replay-15692740-r1/results/relations.incomplete.jsonl`), then
build final `ontop_v1/` with `build_relational.py` (keep `ontop_v1_dryrun/`).

## 2026-12-01 ~01:50 UTC (Claude): next replay set chosen: tasks 85 and 70 (array drafted, NOT submitted)

### Status carried over
- Episode 0050 (job 15692740): still no `relations.jsonl` on disk at 01:12 (only partial r1 file + preempted dir); final `ontop_v1/` not built; `ontop_v1_dryrun/` (7/8 episodes) stands. The user said "the 7 task-67 replays are done"; I read that as the 7 finished (0010 + six). If 0050 has since finished, rebuild: `build_relational.py ontop_v1`.
  NOTE for build_relational.find_runs: it globs `replay-*` and parses `inputs.sha256`; new task-70/85 runs are named `replay-task<T>-<jobid>` and are 67-only in that builder (hardcodes plates/sink): it must be generalized before using them.

### Choice (reasoning, from BDDL goals and raw headers)
- **Task 70 thawing_frozen_food** (goal: `ontop(chicken_breast, plate)`, `inside(plate, microwave)`; scene house_double_floor_lower; objects differ from 67; already used for INSIDE labels; 8 raw episodes in `../data/raw/rawdata/task-0070`, steps 5,777–12,913, total 64,812).
- **Task 85 putting_dirty_dishes_in_sink** (goal: `inside` of plates/bowls in a commercial sink; scene restaurant_diner; the held-out INSIDE task; 4 raw episodes in `raw/rawdata/task-0085`, steps 10,095–12,509, total 45,994). Its goal has no ontop; replayed pairs are inside + ontop(item, sink) (extra labels, not a BDDL goal).
- Not chosen: 62 (goal ontop of egg *halves*, which do not exist in the initial registry), 50/54/91 (inside only; 3.7.2rc1/3.9.0rc9 mixes; same inside labels already exist offline), 82 (excluded earlier), 3/7 (goals not examined).

### Availability checks (verified here)
- Raw recordings: all 12 files exist (list in `tasks70_85_episodes.txt`).
- Pair-object asset MD5s vs recording `expected_file_hash`: task 85 plate lkomhp, bowl fiarri, sink xecfyh **match the installed KOA assets** (no binds needed; 0/149 scene objects differ from installed). Task 70 (assets 3.7.2rc1; installed assets differ): plate kkmkbd and microwave hjjxmi match archived copies already on disk (`feasibility_assets/`, `../data/raw/asset_versions/`); **chicken_breast iuuyre was missing and was fetched** from the pinned archive revision 9f0d57d4… (md5 14a2ffdc… matches; `feasibility_assets/behavior-1k-assets-3.7.2rc1__iuuyre.encrypted.usd`, log `task70_chicken_asset_fetch.log`). Only 3 USDs are bound for task 70 (not 4: no sink/fridge needed), none for 85.
- Scene lookups (available_tasks.yaml, full scene json, room instances) resolve for both tasks.
- Mismatch vs installed assets is the norm for 3.7.2rc1 recordings (284/284 scene objects in task 67 differ and the 67 replays still completed; task 70: 128/128 differ), so the same risk profile as 67 applies to 70, but 70's replay is unproven.

### New files (nothing existing modified)
`replay_relations_task.py` (copy of replay_relations.py with TASK_SPECS {67,70,85} and `--task`), `replay_relations_task.sbatch` (copy of the 67 launcher: args TASK RAW [RESUME]; per-task binds; run dirs `replay-task<T>-<jobid>[-r<N>]`),
`replay_relations_tasks_array.sbatch` (`--array=0-11%2`, 02:00, interleaved 85/70), `tasks70_85_episodes.txt`.
Pairs: 70 = inside(plate_79|plate_78, microwave_hjjxmi_0) + ontop(chicken_breast_81, plate_79|plate_78) (+nextto/touching/under for the 2 ontop pairs);
85 = inside and ontop for plate_134, plate_133, bowl_136, bowl_135 vs commercial_kitchen_sink_xecfyh_0 (+3 extra predicates per ontop pair).
**CPU tests passed** (REPLAY_CPU_CHECK=1 through the real sbatch and through the array script, index 0 and 1): plan resolves, asset MD5 check against the mounted/bound USDs passes. Logs: `cpucheck_task70.log`, `cpucheck_task85.log`, `cpucheck_array{0,1}.log`; dirs `replay-task*-cpucheck-*` (fixtures).
**Not tested:** any GPU run, the resume path for the new scripts, the microwave/chicken scene restore, whether chicken_breast/plate contacts behave, whether `inside(plate, microwave)` with an articulated door is stable during playback.

### GPU-hour estimate
Fit to the 7 finished task-67 runs: wall ≈ 20 min fixed + ~2 min per 1,000 steps (5,692→32 min … 7,196→37). 12 episodes, 110,806 steps: 12×20 + 2×110.8 ≈ **462 min ≈ 7.7 GPU-h**. Realistic range **8–13 GPU-h** after allowing for slower scenes (restaurant_diner/house_double_floor_lower), 8 core + 12 extra queries per row for task 85, and preemption losses (2 of 8 earlier runs were preempted). With `%2`: about 5–7 h wall if the queue is free.

## 2026-12-01 02:35 UTC (Claude): episode 0050 finished; FINAL `ontop_v1/` built
- `replay-15692740-r2/results/relations.jsonl` (episode 0050; job 15692740 preempted twice, chain r0→r1→r2) VERIFIED: 6,639 rows complete, no gaps/missing values, 0 Tracebacks;
  resume prefix from r1 (60,381 keys) identical (0 mismatches). Replay `inside` first true at raw row 6097 = offline geometry first-true 6097 (alignment check passes; now 8/8 episodes).
- Build: `ontop_v1/` via `build_relational.py ontop_v1` (log `ontop_v1_build.log`; 8 of 8 episodes, 0 skipped). 28,864 rows, schema == samples.parquet, unique sample_ids, splits match OPEN. `ontop_v1_dryrun/` kept.
  Labels (−1/0/1): ontop 653/5138/1425; nextto 1809/3412/1995; touching 673/4963/1580; under 414/6802/0. sha256 in `ontop_v1/dataset.sha256`
  (samples 0efe2890…, extra 97e6b84f…). Same caveats as the dryrun note (no held-out task, `under` has no positives, nextto flickery, crops not eyeballed).

## 2026-12-01 03:25 UTC (Claude): generalized builder `build_relational_v2.py`; crop QC; tested on finished 70/85 episodes

### Array status at 03:18
15698867: 3 of 12 finished (task70 eps 0050, 0060; task85 ep 0010), 4 running, 5 not started; no Tracebacks. A detached background job (scratchpad `final_build.sh`) waits for all 12
`relations.jsonl` and then runs `build_relational_v2.py ontop_v2 --tasks 70 85` + crop sheet + sha256 (12 h cap). **`ontop_v2/` does not exist yet.**

### New files (nothing existing modified)
- `build_relational_v2.py`: object pairs, assets, scales, group come from each run's relations.jsonl header (ontop pairs; `inside` rows not rebuilt, INSIDE labels exist offline). Static (unserialized fixed) objects take the template root pose, others recorded poses; builder asserts header and recording asset hashes agree.
  Splits: `known_splits()` unions OPEN, INSIDE v2 and data_state assignments and **asserts no conflicts** (0 conflicts found; task 70 eps 14000–14007 same in all sources; state tasks 0/77/89 are not in this set); task 85 → `test_heldout_task`.
  New sidecar columns: `window_true_frac` (fraction of true labels in the ±5-row window, to allow relabeling flickering rows later) and `conflicting_referent` (see below). Run with the `pyusd` array: `build_relational_v2.py OUT --tasks 70 85 [--workers N]`.
- `crop_sheet.py` (QC contact sheet of crops).
- **Regression test passed:** `build_relational_v2.py ontop_v2_regress67 --tasks 67` reproduces `ontop_v1/samples.parquet` exactly (28,864 rows, `DataFrame.equals` True); sidecar identical except the `evaluator` string. (Fixture dir kept.)
- Test builds on the finished episodes (fixtures, NOT final): `ontop_v2_test_partial2/` (task 70 eps 14000, 14001; task 85 ep 17000).

### Row-alignment check for tasks 70/85 (verified)
Replay `inside` first-true raw row equals the offline-geometry first-true row for all 8 checked pairs: 70: 9486 (ep 700050), 7532 (700060); 85 (700010): plates 9660/9975, bowls 3868/3650. plate_78 never enters the microwave in the two task-70 episodes (both agree: no positives).

### Crop QC (visual) of `ontop_v1/crop_sheet.png` (24 tiles) and the 70/85 test sheet (18 tiles)
- OK: positives show a plate resting in/on the sink; negatives show a held/away plate; −1 tiles are gray fridge-door views (not_visible) as intended.
- **Real issue found (not a bug in code): referent ambiguity.** Queries say "the plate"; with two plates, the same frame often has one plate on the sink and the other in the gripper, with opposite labels and nearly the same crop.
  In ontop_v1: of 1,076 frames with both plates labeled, 352 have opposite labels; 252 of those have crop IoU > 0.5 (114 > 0.8). For nextto 419 opposite, 412 with IoU > 0.5. Label rule left as in INSIDE (not changed without approval);
  v2 sidecar adds `conflicting_referent` so training can drop or down-weight them (ontop_v1's sidecar lacks the column; compute in `ontop_v2_regress67/samples_extra.parquet`, 1,882 rows flagged there).
- Crop-script bug fixed (printed `DataFrame.flags` instead of the column) — QC script only.
- Task 70 chicken/plate: a few "label 1" crops (e.g. ep14000 f5613 touching, ep14001 f15880 ontop) show an empty dark plate seen edge-on with no visible chicken. Not resolved (grazing view or chicken hidden vs. a projection/pose problem); depth check passes because the plate surface supports the chicken box. Treat chicken ontop positives with care.
- Task 85: "plate is on top of the sink" positives include frames where the labeled plate sits (stacked) in the sink while the other plate is held above it (same referent ambiguity).

### Data properties of the first finished 70/85 episodes (replay file, verified)
- Task 70 ep 0050: `ontop(chicken_breast_81, plate_79)` true on 8,819 rows but with **508 flips between rows 5526–9993 (median run 2 rows)**: contact chatter, so the ±5-row band turns ~83% of that pair's rows to −1 in the test build (ontop: 1,953 labeled of 4,654 rows in the test sheet; 2,577 offset_uncertain).
  The simulator is stable-looking visually (chicken on the plate); the labels are not. `window_true_frac` is stored so these can be relabeled by majority if you approve; not applied.
- Task 85 ep 0010: ontop(bowl_135, sink) clean (1 flip); ontop(plate_*, sink) mostly false (plates stack inside the sink, which is the `inside` goal) — few ontop positives (97 test rows).
