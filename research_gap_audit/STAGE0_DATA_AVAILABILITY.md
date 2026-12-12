# Stage 0 data availability: what exists for Stage 1/2, and what is on koa

Stage 0, Workstream 3. 2026-11-30. Static audit; no simulator, GPU or network.

Tags are as in `ORACLE_SWITCH_AUDIT.md`:
- **[code]** pinned git source;
- **[record]** committed team record;
- **[schema]** the team's description of bucket files;
- **[local]** checked on koa by me;
- **[unestablished]** no source or record available.

**Headline.**
- Almost everything Stage 1 needs **exists**. Privileged per-phase labels, restorable failure snapshots, synchronized frames and the detector's per-sample scores were all produced by the team in October.
- **None of it is on koa.** It sits in `gs://behavior-26/...` and on team workstations (`/mnt/nvme`, b3iq), and koa has no `gcloud`/`gsutil` [local].
- The **only** local evidence for the detector baseline is the committed aggregate `phase_done/results/SUMMARY.txt`. I did not reproduce it. I checked its arithmetic (§8).

## 1. Do the follower rollouts carry per-phase privileged success labels?

**Yes, in the bucket; not locally.**

The single-phase follower rollouts are `gs://behavior-26/fleet/rollouts/{pilot2_20261007, new50_25ep_20261008, new50_25ep_retry_20261009, new50_main_20261008}`:
- Policy `instr100_35k_54999`, `time_warp 2`, start from a mid-demo phase-start snapshot, fixed budget.
- Each recording holds:
  - `result.json` with `detector_outcome ∈ {verified_phase_success, phase_budget_exhausted, unscored_unbound, completion_pending_not_failure, detector_already_satisfied}` and `evidence.offline_replay.first_fire_attempt_step`;
  - `detector.jsonl.gz`: the reviewed `shared_skill_detectors_v1` record **every 3 sim steps**, with per-candidate evidence (`held`, relation values, dwell).
- Sources: `phase_done/README.md:34, 51-54` [record]; GCS survey items 1 and 3 [schema].

**Counts [record].**
- `phase_done` sampled **3,777** attempts of **15,233** usable (`make_jobs.py`, seed 20261016). Usable means bound, with outcome success or budget-exhausted.
- **784** of them are in the validation split: 381 successful, 403 stuck.
- The figure "3,830" in the brief appears in no local record. **Please confirm its source.**

**Caveats [record].**
- Navigation phases are never run.
- The policy differs from the shipped `c_gp1k_999`.
- Runs continue to the budget after success, so labels must be cut at the fire step.

**End-to-end rollouts [schema].**
- `fleet/e2e/{c_gp1k_999,follower}`: 198 + 196 rollouts.
- Per-phase `phase_checks` record `how ∈ {checker, detector, timer}`. This is the privileged completion under the gated sequencer (`ORACLE_SWITCH_AUDIT.md` §2.5).

## 2. Can failed-phase snapshots be restored with joints and attachments intact?

**Yes, with team evidence. I re-verified nothing in simulation.**

- **Snapshot format.** `og.sim.dump_state(serialized=False)` includes joint positions and the robot's assisted-grasp constraint parameters. `_load_state` re-creates the AG joints (`rewind.py:1-16, 238-300` at `f93a3459e`) [code].
- **Restore steps.** `restore()` re-keys the robot name (fixes the 2026-09-29 silent robot-skip bug), re-pins drive targets and settles. With `do_regrasp=False` it fabricates nothing [code].
- **Team verification [record]:**
  - held objects survive restore plus 300 policy steps (2026-09-21);
  - `compare_replay_snapshots` matched **18/18 saved states exactly**, including grasp state and particles, across 3 tasks (2026-10-06 notes);
  - a paired restore matched object centres exactly, with robot joints within 1e-4 (astra README l.2564).
- **Where the snapshots live.** Failure snapshots per harvest case (`gs://behavior-26/harvest/new50_*`, `snapshot_gcs`) and `end_state.pt` per rollout recording [schema].
- **[unestablished]** Exact restore of **articulated object joints** (doors, drawers) in a failure snapshot has no dedicated check. `dump_state` covers all object joints [code], but no recorded test isolates them.
- **Version risk.** Snapshots must be restored by the OmniGibson version that wrote them. The 2026-10-04 notes record a v3.9.2 → v3.9.3 split between probe arms.

## 3. Is demo state playback available at the needed temporal resolution?

**Yes.**
- Raw 2026 demo HDF5 files store state per 30 Hz step. All 20,000 are on HF at pinned revision `f9d29011`, inventoried by `grasp_marker_inventory` [local].
- The team's `validate_demo_detectors.py --fast` loads and physics-steps every recorded state and samples predicates at 10 Hz plus annotation boundaries. Recorded snapshots match exactly, but `--seek` (skipping physics) is wrong for carried objects (notes 2026-10-06) [record].
- **Local copies.** Only the 10 task-0008 episodes from the OPEN pilot [local].
- **Contact caveat.** `ontop` needs contact-enabled playback; the official `replay_obs.py` disables contacts. This is a prior-audit finding.

## 4. Do annotated skill segments carry reliable object arguments?

**Reliable as categories; not as instances on the planner tasks.** Source: `grasp_marker_inventory` per-demo inventory [local]:

| Cohort | Exact instance names | Unique prefix match | Ambiguous prefix | Unresolved |
|---|---|---|---|---|
| Original 50 (tasks 0-49) | 377,767 (97.7%) | 0 | 0 | 8,824 |
| New 50 (tasks 50-99, the planner tasks) | **0** | 106,650 (41%) | 112,265 (44%) | 39,083 (15%) |

- Some names are not scene categories at all (`chair`, `cabinet`, `sink`, `kitchen_door`). They need stem or synset resolution; see `PHASE_PREDICATE_MAPPING.md` §3.2.
- Phase **boundaries** lag the physical event: the reviewed detector fires 1-20 s *before* the annotated end, and for pick/place the median is 4-6 s [record].
- Segment ordering is consistent once navigation is removed, for 7 of the 9 mapped tasks.

## 5. Can image observations be synchronized with simulator labels?

**Rollouts: yes, by construction.**
- `trajectory.hdf5` stores 224×224 JPEGs per camera per 30 Hz step, together with proprio, joints and `intended_phase`. Its manifest states `observations[i] → actions[i] → observations[i+1]`.
- `detector.jsonl.gz` is logged on the same sim-step clock.
- In the e2e MP4s, frames equal sim steps (3,618 frames = 3,618 steps) [schema].

**Demos: offset-dependent.**
- The OPEN pilot measured published frame *i* ↔ raw state *i−2* for object state (proprio *i−1*) on task 0008. That residual is unresolved at ≤1 frame.
- The marker inventory measured robot joints at *i−1* for 7 episodes across both cohorts [local].
- Neither was measured on the 9 mapped tasks.

**Resolution mismatch.** Rollouts were recorded at 224² (and 448² head in the e2e MP4s), while serving uses 720/480. The phase_done README flags this [record].

## 6. Can detector predictions and ground truth be compared offline?

**Yes, from bucket files; no, from local files.**
- `gs://behavior-26/models/phase_done_20261016/results/<task>.scores.npz` holds per-sample `P, Y, S, G, V` (phase, label, source, recording, validation flag) for six variants.
- `<task>.report.json` holds per-rollout firing times [record].
- Ground truth there is the same privileged detector we would use as the Stage 1 oracle. An offline confusion analysis at decision points needs only those files plus `detector.jsonl.gz`. It needs no simulator.

## 7. Can the existing phase-detector scores be reproduced from stored outputs?

**Not on koa.**
- Reproduction needs the checkpoints (`models/<task>/model.npz`, 88 MB), the encoded recordings (~5 GB) and the scores.
- The team's `check_parity.py` reproduced training-time scores from the exported checkpoints on 98 validation recordings (max diff 4.8e-7) [record].
- That is the team's reproduction, not mine.

## 8. Baseline figures: 73% correct switches, 34% wrong switches

**Source.**
- `phase_done/README.md:8-10, 105-116` and `results/SUMMARY.txt:46-50` (`f15b93a9e`, Igor Molybog, 2026-10-16).
- Restated by `stage0/scripts/restate_phase_done_counts.py` → `stage0/evidence/phase_done_restated.json`.

**Arithmetic check (only check possible locally):** 278 / 381 = **0.730** and 138 / 403 = **0.342**. The component counts sum correctly. The table below restates the published counts; I did not reproduce them.

| Validation rollouts (784, single-phase, 50 tasks pooled) | phase_done model | Current hold rule (replayed offline) |
|---|---|---|
| **Successful attempts (381)**: switch within −1..+5 s of detector success | **278 (73.0%)** | 91 (23.9%) |
| … switched early | 43 | 60 |
| … switched late | 31 | 110 |
| … never switched | 29 | 120 |
| Median delay after success | 1.0 s | 3.5 s |
| **Stuck attempts (403)**: switched anyway (wrong) | **138 (34.2%)** | 256 (63.5%) |
| … correctly held | 265 | 147 |

What these numbers are, and are not:
- **Not decision points of the deployed planner.** They are offline firing times on single-phase rollouts that start from demo snapshots, with no e2e drift.
- **"Correct" means agreement with the privileged reviewed detector**, i.e. our Stage 1 oracle. It does not mean agreement with a human.
- **The comparison rule is the hold advance alone**: proprio still for 1 s, with demo p10 as minimum dwell. It excludes the timer deadline that the shipped planner also uses.
- **The policy is `instr100_35k_54999`**, not the shipped `c_gp1k_999`.
- **Navigation is absent.**
- **Per-skill and per-task event-level tables cannot be built locally.** `SUMMARY.txt` has per-task *sample-level* rollout balanced accuracy only. For the 9 mapped tasks it ranges from 0.756 (putting_dirty_dishes_in_sink) to 0.940 (boxing_food_after_dinner).
- **The published report is the only available evidence** for the 73% / 34% figures.

## 9. Which datasets can support which Stage 1 element

| Need | Best existing source | On koa? | To make it usable |
|---|---|---|---|
| Starting snapshots, paired across arms | Harvest failure snapshots (`harvest/new50_*`, train instances); demo phase-start snapshots (`fleet/manifest`, `SNAPSHOTS/<task>/<episode>/`) | No | Fetch for the chosen chains (§4 of the mapping); restore with the writing OmniGibson version and `do_regrasp=False` |
| Oracle predicate at phase end | Reviewed detectors (`skill_detectors.py`; contracts built live by `bind_live`) | Code yes (remote branch) | Restrict to the vocabulary (`Inside`/`OnTop`/`Open` + AG held); add the bounded-window rule in the client harness |
| Arm A (existing advancement) | Submission `PhasePlanner` (timer + 1 s hold) | **No** (`openpi-comet-b1k` `05986c1` not local) | Obtain `phase_planner.py`, or re-implement it client-side from its documented rule (`pace·dur_q90_s`; moved-then-still 1 s; p10 min dwell) |
| Optional Arm A2 (end-of-phase detector) | `phase_done` checkpoints | No | Fetch 88 MB; needs a SigLIP encoder at serve time |
| Per-phase outcome measurement in every arm | Reviewed detector as a shadow observer (already logged every 3 steps in rollouts) | Code yes | — |
| Offline RQ2 baseline (detector vs privileged truth) | `phase_done` `scores.npz` + `report.json`; rollout `detector.jsonl.gz` | No | Fetch; then per-skill confusion at decision points is a CPU job |
| Stage 2 hard negatives (failed attempts) | Stuck (`phase_budget_exhausted`) attempts among the 15,233 usable rollouts (`fleet/rollouts`; 403 in phase_done validation; total stuck count not recorded locally), 3-camera JPEG + proprio | No | Fetch per task; labels from `detector.jsonl.gz`; restrict to {open, inside, ontop} candidates |

## 10. Technically unavailable or uncertain

1. **GCS access from koa.** Every per-rollout, per-sample and per-snapshot artifact above needs it.
2. **`detector_sequence` implementation** and the e2e per-phase timer duration (`ORACLE_SWITCH_AUDIT.md` §2.5).
3. **Submission `phase_planner.py` source.**
4. **Physical (not annotation) support of each mapped postcondition** in demos. This needs either the team's v7/v8 per-phase validation outputs (`/mnt/nvme/eval_local/new50_detector_validation_*`) or a contact-enabled replay.
5. **Restore of articulated joints** in failure snapshots has no isolated check.
6. **Source of "3,830 follower rollouts"** is unknown.
