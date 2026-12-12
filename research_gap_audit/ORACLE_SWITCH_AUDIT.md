# What the previous oracle experiments did: AutoPhaseOracle, the oracle sequencer and `fleet/e2e`

Stage 0, Workstream 1. 2026-11-30. Static source and record audit: no simulator, no GPU, no network.

**Tags.**
- **[code]**: read in a pinned git object.
- **[record]**: a committed team record (experiment file, result JSON or notes), not re-derived by me.
- **[schema]**: known only from the team's machine-readable description of bucket files.
- **[unestablished]**: no source or record available.

Every excerpt cited below is reproduced, with its line numbers, in `stage0/evidence/ws1_source_excerpts.txt`. Blob IDs
are in `stage0/evidence/ws1_blob_ids.txt`. Regenerate both with `stage0/scripts/collect_ws1_evidence.sh`.

## 0. Bottom line

1. **There were five distinct "oracle" mechanisms, not one.** They must not be merged.

   | Mechanism | What it does | Category |
   |---|---|---|
   | `AutoPhaseOracle` | Rewrites the label from (q, held objects) | Privileged **relabeling** |
   | `PhaseOracle` | A human types the label | Human relabeling |
   | `FixedPhase(advance=True)` + `PhaseChecker` ("oracle sequencer", `--resume_labels sequence`) | Holds the current demo label until a privileged checker confirms the phase | **Gate**, no per-phase timeout |
   | `StateReplanner` (`--resume_labels replan`) | Re-derives the label from state every step; forward steps still wait for the checker | Privileged relabeling plus a forward gate |
   | `--resume_labels detector_sequence` (the **`fleet/e2e`** harness) | Holds each label until the reviewed skill detector or the checker confirms it; otherwise a **timer** advances it | **Gate + timer fallback** |

2. **The `fleet/e2e` experiment behind "0 successes in 394 rollouts" was an outcome-gated sequencer.** It was not a relabeling oracle.
   - The 394 rollouts are 198 (`c_gp1k_999`) + 196 (`instr100_35k_54999`) end-to-end rollouts from step 0 of held-out demos.
   - Labels advanced on privileged physical completion, or on a timer.
   - On the 198 `c_gp1k_999` rollouts, 659 phase records were closed as follows:
     - **checker: 372**
     - **timer: 65**
     - **reviewed detector: 22**
     - already satisfied: 2
     - not applicable: 1
     - no completion: 197 [record]
   - This **contradicts anchor §4.5 and §5.1** and `existing_vs_proposed.md` §1. Those documents treat 0/394 as an "oracle phase label" result for a mechanism that "does not know the physical outcome".
3. **What that experiment did not do.**
   - No comparison arm on the same starts: no timer-only arm, no sham.
   - The hold was not bounded at one extra window.
   - The only reported outcome was task success / Q, which sat at the floor.
   - Per-phase completion (`phase_checks`) was recorded in every rollout, but only for the gated arm.
4. **Stop condition 1 (anchor §11) is partly triggered.**
   - Physical outcome-gated advancement *has* been run.
   - What remains untested is the *controlled comparison*: whether gating on the outcome beats the existing advancement and a matched-rate sham, on the same snapshots, measured by next-phase and short-chain success.
   - The bounded "one extra window" rule is also untested.
   - See §5.

## 1. Sources

| Ref | Commit | What it holds |
|---|---|---|
| local HG-DAgger snapshot | no `.git`, files hashed | `quest_teleop/{auto_phase_oracle,phase_oracle}.py`. Oldest AutoPhaseOracle: q + grippers rule, `picking_up_trash` only. Identical copy in `og/src`. |
| `origin/challenge/pi05-baseline` | `f93a3459e` (2026-10-16) | `quest_teleop/auto_phase_oracle.py` (`FixedPhase`, `StateReplanner`, `AutoPhaseOracle`), `quest_teleop/phase_checker.py`, `OmniGibson/omnigibson/eval/eval.py` (`--resume_labels`) |
| `origin/feat/47-phase-detector` | `c90176688` (2026-10-16) | `astra_phase/skill_detectors.py`, `astra_phase/skill_detector_omnigibson.py` (reviewed detectors); `phase_detector_47/` (WRITEUP, experiments 06/17/23/29/33/34, `results/rollout_pace.json`); `BEHAVIOR_2026_NOTES.md` up to 2026-10-06; GCS survey note |
| `origin/feat/phase-done-detector` | `f15b93a9e` (2026-10-16) | `phase_done/` README + `results/SUMMARY.txt` (the end-of-phase detector), `new50_phase_plans.json` (the submission planner's plans) |

**Not available anywhere on koa [unestablished].**
- The implementation of `--resume_labels detector_sequence`: zero files in all 230 remote branches.
- `vm_e2e.sh` and `e2e_resume.py`, the `fleet/e2e` launcher and runner.
- The submission planner `openpi-comet-b1k/src/openpi/shared/phase_planner.py` (commit `05986c1`). It is not in any local openpi-comet branch.
- Every per-rollout file in `gs://behavior-26/...`. There is no `gcloud`/`gsutil` on koa.

What is known about `detector_sequence` comes from three places:
- the result-JSON schema recorded in the team's GCS survey [schema];
- the aggregate `results/rollout_pace.json` [record];
- experiment records 06, 17, 23 and 29 [record].

`fleet/e2e/` is a **GCS prefix** (`gs://behavior-26/fleet/e2e/{c_gp1k_999,follower}/`), not a repository directory.

## 2. Each mechanism, traced

### 2.1 `AutoPhaseOracle`: privileged relabeling

**Code (local snapshot `auto_phase_oracle.py:44-62, 149-165`; same body on the branch at `:227-279`) [code].**
- Every step, the rule `_phase_picking_up_trash(q, held_categories)` maps two inputs to one of four labels:
  - the number of deposited cans (`round(q·3)`);
  - the categories held in `_ag_obj_in_hand`.
- `forward` writes `obs["subtask"] = phase` and then **always** calls `base.forward`.
- There is no completion test and no hold, and it never blocks advancement.
- Any task without a rule gets `""`, which means task-only.
- Only `picking_up_trash` has a rule.

**Signal.** Privileged state (q, AG constraint). The label can move backwards, e.g. after a drop.

**Result [record, notes 2026-09-28 l.1900].**
- Rule oracle q = 0.083, against 0.333 for both task-only and self-predicted (arm 5999, trash 311-314).
- Cause: the rule merged approach and grasp.

### 2.2 `PhaseOracle`: human relabeling

- **Code (`phase_oracle.py:97-107`) [code].** A keyboard thread moves an index along the demo-prior order, and `forward` writes `obs["subtask"]`. Again, nothing is gated.

### 2.3 Oracle sequencer: `FixedPhase(advance=True)` + `PhaseChecker` (`--resume_labels sequence`)

**Wiring (`eval.py:978-991, 1154-1186`) [code].**
- A resume list gives one snapshot per rollout, with labels.
- `FixedPhase.set_label(label, sequence=<later labels of the same demo>, advance=True)` is called **after** `rewind.restore`.
- The order matters: q0 and held0 come from the restored state, which fixed the 2026-09-30 "done at step 0" bug [record].

**Gate (`auto_phase_oracle.py:117-137`) [code].**

```
elif self.checker is not None and self.checker.check(self.step) and self.advance and self.sequence:
    self.label, dd = self.sequence.pop(0) ...           # advance ONLY when the checker reports done
obs["subtask"] = self.label                             # otherwise the SAME label is re-sent
```

- If `check()` is False, the label is unchanged on every step. The follower is held on the phase.
- There is no per-phase timer in this code.

**Episode end.**
- The loop `while not (terminated or truncated)` (`eval.py:1203`) ends only on the task's own termination or the episode budget.
- The budget is `--max-steps`, by default 1.5× the mean demo length (`eval.py:87-91`). The September probes used 120 s.
- A never-completed phase therefore **holds the label until the episode budget ends**.

**Checker signals (`phase_checker.py:30-47, 212-267`) [code], all privileged.**
- **move to:** base within a demo-calibrated radius, *and* base speed < 0.05 m/s for 0.5 s. A new grasp of the target also counts.
- **pick up:** an object of the target category is in an AG constraint (or within 25 cm of a gripper and lifted 5 cm), is NEW relative to `baseline_held`, and persists for `HOLD_STEPS` = 15 steps.
- **place / everything else:** **task q increased** since the phase began.
- **place on the floors:** the object is released and stays released for 30 steps.
- This is privileged physical verification. However, place completion is the **goal-level q**, not a per-object `inside`/`ontop` predicate. An unrelated goal atom becoming true would also pass.

**Results [record, notes l.2199-2205, 2257-2268].**
- 48 demo-phase starts, 120 s, 35k follower: sequencer +0.104 Δq vs pt50 task-only +0.215.
- With a base-stop handover: +0.148 vs +0.235.
- There was **no timer-advanced or sham arm**. The comparison was against a *different policy*.

### 2.4 `StateReplanner` (`--resume_labels replan`)

**Code (`auto_phase_oracle.py:152-225`) [code].**
- The label is re-derived from privileged state every step: what is held, distance to the item or container, and items remaining.
- `label()` lines 193-204 make a **forward** transition (move→pick/place, pick→place) wait for the checker's persisted `done`. A regression (a drop) re-issues "pick up" immediately.
- Tasks: `picking_up_trash`, `collecting_aluminum_cans`.

**Result [record, l.2257-2268].**
- Re-plan +0.121 vs sequencer +0.148 (paired −0.027 [−0.069, +0.016]).
- Re-issued pick-ups completed 12 of 25 times, with a median of 33 s.

### 2.5 `fleet/e2e`: `--resume_labels detector_sequence` (the 394 rollouts)

**What is recorded [schema + record].**
- **Starting state.** Each job starts at **step 0** of a held-out demo, instances 295-300, 2 per new task: 100 jobs, 2 envs each. `--subtask_source prompt`, `--time_warp 2`, official 1.5× budget.
- **Runs.** `c_gp1k_999` was run on 2026-10-14 (198 result JSONs). `instr100_35k_54999` ("follower") was run on 2026-10-15 (196 result JSONs).
- **Advancement.** "Each label advances when the reviewed skill detector [or the checker] confirms it" (exp 06 l.36, exp 17 l.25).
- **Result JSON fields:**
  - `phase_checks[{idx, label, skill, begin_step, done_step, how ∈ {checker, detector, timer, not_applicable, null}, bound, reason, status}]`;
  - `e2e{phases_total, budget_steps, phases_done_detector, phases_done_checker, phases_timer, phases_advanced, stalled_on}`.
- **Interpretation.** The survey note says the frames carry "sequencer labels, some from the timer". The `how = timer` value and the `phases_timer` counter together show that the **timer advanced the label**.

**Reviewed skill detectors (`skill_detectors.py`, `skill_detector_omnigibson.py`) [code]. These are the closest existing analogue of our oracle.**
- **Placement** (`:391-401`): the exact relation conjunction from the BDDL goal (e.g. `Inside`, `OnTop` from `obj.states[...]`), **AND `held = False`**, plus `must_observe held` during the attempt.
- **Pickup** (`:371-389`): `held` (AG `_ag_obj_in_hand[arm] is obj`), lifted ≥ 3 cm, 0.5 s dwell.
- **Articulation** (`:404-416`): a named joint past a calibrated fraction.
- **Navigation** (`:506-513`): base distance and speed.
- **Unknowns.** Missing measurements count as *unknown*, not *false* (`truth()`).
- **Timeout.** Each contract has a `timeout_s` (default 60 s, `:171`). Timeout produces `status = timed_out` (`:352`), described as "budget exhaustion, not proof of an irreversible physical failure".
- **Sim states read.** `STATE_CLASSES` maps to OmniGibson `Inside`, `OnTop`, `Open`, `NextTo`, ... (`skill_detector_omnigibson.py:15-20, 171-176`).

**Aggregates for `c_gp1k_999` (`results/rollout_pace.json`) [record].**
- `completed_by`: checker 372, timer 65, detector 22, already_satisfied 2, not_applicable 1. That is 462 of the 659 phase records.
- The detector bound and fired on only 22 phases. **81% of completions were by the older `PhaseChecker`**, whose place rule is q-increase (§2.3).
- The 197 records without a completion match roughly one unfinished phase per rollout (198 rollouts).
- The team describes many rollouts as "stall in one phase until the time budget ends" (exp 18 l.29, exp 17 caveat 3).

**Outcome [record].** 0 successes in 394 rollouts; mean Q 0.010–0.017 (WRITEUP l.5, exp 29 l.70-73).

**[unestablished] items:**
- The per-phase timer's duration. It could be the contract `timeout_s`, the plan's `dur_q90_s`, or something else.
- The priority between checker and detector when both are bound.
- Whether a timer advance was logged as `how = timer` for every timed-out phase.
- The per-rollout counts. These need `gs://behavior-26/fleet/e2e/*/out/*/json/*.json`.

### 2.6 Existing advancement in the submission

**Submission `PhasePlanner` (openpi-comet-b1k `05986c1`) [record, source not local].**
- Fixed per-task phase sequence: `new50_phase_plans.json`, one source demo per task.
- Advances on either of:
  - a **timer**, deadline `pace × dur_q90_s`, pace 1.0;
  - a **1 s proprio hold**: robot moved, then still for 1 s.
- No learned model, no physical-state check (`phase_detector_47/notes/working-log.md:27-28`, `phase_done/README.md:14-18`).
- It runs **server-side** inside `eval_b1k_wrapper` (`PhasePlanner.step(proprio)`). The server has no simulator state.

**`phase_done` (the "end-of-phase detector") [record].**
- What it is: a per-(task, phase) ridge model on frozen SigLIP (3 cameras, 8 s history).
- Trained with labels from the privileged `shared_skill_detectors_v1`.
- Evaluated **offline** only. "Not yet wired into the policy server" (commit message `f15b93a9e`; README l.169-173).
- **Never run in closed loop.**

**Classifier planner (exp 29) [record].**
- Non-privileged phase classifier + tracker + timer deadline. A **rollback** after 5 s of votes acts as a retry.
- Run closed loop against timer + hold in 12 rollouts. Q = 0 in both arms.

## 3. The ten questions

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Exact transition signal | AutoPhaseOracle: (q, AG-held categories) every step. Sequencer: `PhaseChecker.check()` True (base stop in radius / new AG grasp held 15 steps / q increase). `fleet/e2e`: reviewed detector `succeeded` **or** checker done, else timer. | [code] §2.1, §2.3; [schema/record] §2.5 |
| 2 | Actual simulator postconditions? | AutoPhaseOracle: no, it maps state to a label. Sequencer: yes for grasp and navigation; place = goal-q increase, not a per-object predicate. `fleet/e2e`: yes; the reviewed detectors read OmniGibson `Inside`/`OnTop`/`Open` + AG `held` (detector path 22/462; checker path 372/462). | [code] [record] |
| 3 | Only `obs["subtask"]`, or prevented advancement? | AutoPhaseOracle and PhaseOracle: label rewrite only. Sequencer and `detector_sequence`: **prevented advancement** (label held until confirmed). The mechanism is still `obs["subtask"]`: holding = re-sending the same label. | [code] `auto_phase_oracle.py:128-135` |
| 4 | Held the follower when the predicate was false? | Yes, in `sequence` / `detector_sequence` / `replan` (forward steps). No, in AutoPhaseOracle. | [code] |
| 5 | Phase never completes? | `sequence`: label held until the episode budget; the rollout ends in that phase. `detector_sequence`: per-phase timer advanced 65/659 phase records (c_gp1k_999); ~1 phase per rollout was still unfinished at the budget. | [code] `eval.py:1203`; [record] `rollout_pace.json` |
| 6 | Timeout fallback? | `sequence`: none per phase (episode budget only). `detector_sequence`: yes, duration **[unestablished]**. Submission planner: yes (`pace × dur_q90_s`). | [code] [schema] [record] |
| 7 | Another execution window? | Implicitly: holding the label lets the follower keep trying until confirm, timer or budget. It is **unbounded** (no "one extra window" rule). Exp 29's classifier rollback is a non-privileged retry. | [code] [record] |
| 8 | Difference from the end-of-phase detector | `phase_done` is learned, non-privileged and per (task, phase), trained on the *same privileged detector* as its ground truth, and evaluated offline only. The oracle sequencer uses the privileged check directly and never advances on False except by timer. The shipped mechanism is neither: it is timer + 1 s proprio hold. | [record] §2.6 |
| 9 | Which proposed mechanisms were already tested | See §5.1. | |
| 10 | What is genuinely new | See §5.2. | |

## 4. The four categories the request asked to separate

| Category | Who did it | Where |
|---|---|---|
| **Privileged phase relabeling** | `AutoPhaseOracle` (trash); `StateReplanner` (trash, collecting) | §2.1, §2.4 |
| **Privileged physical-state verification** | `PhaseChecker` (grasp, base, goal-q); reviewed detectors (`Inside`/`OnTop`/`Open`/held composites). Also used as *labels*: phase_done training, harvest admission, demo validation (425 of 559 manipulation phases confirmed on reviewed held-out demos, v7) | §2.3, §2.5; astra README l.690-697 |
| **Actual phase-advancement gating** | `FixedPhase(advance=True)` (Sept probes, 48 starts); `detector_sequence` (`fleet/e2e`, 394 rollouts) | §2.3, §2.5 |
| **Timeout-based advancement** | Submission PhasePlanner (`pace × dur_q90_s`, always); `detector_sequence` per-phase timer (65/659); exp 29 deadline | §2.5, §2.6 |

## 5. Tested vs new

### 5.1 Already tested: do not repeat as if novel

1. **Privileged outcome-gated advancement with timer fallback, full tasks.**
   - `fleet/e2e`, 394 rollouts, 0 successes.
   - Shows that gated labels alone do not make the follower finish whole tasks.
2. **Privileged gating without a timer, short horizon.**
   - Sept probes, 48 starts, 120 s.
   - Weaker than pt50, but against a different policy.
3. **Composite placement postconditions**, `relation AND NOT held`, with dwell. Implemented and reviewed on demos.
4. **Grasp checkpoint.** AG `held`, lift and dwell, in both checker and detector.
5. **A learned visual "phase done" detector** trained on privileged labels (`phase_done`). Offline only: 73% / 34%.
6. **Retry by rollback** (non-privileged, exp 29) and **scripted privileged recoverers** (`priv_*`).

### 5.2 Not tested: what the anchor's Stage 1 actually adds

1. **A controlled comparison on identical restored snapshots.** No experiment compared the arms below with the same follower, prompts, snapshots and budget:
   - oracle gate;
   - existing advancement (timer + hold);
   - matched-rate sham.

   Exp 29 compared timer vs classifier (no oracle arm, Q = 0). `fleet/e2e` had only the gated arm.
2. **The bounded hold.** Exactly one extra execution window, then advance. Prior gates held until confirmation or an unknown timer.
3. **Phase-level and short-chain metrics as the primary outcome.**
   - `phase_checks` exist for the gated arm only.
   - Nobody has compared next-phase success across arms.
   - The team's own recommendation (WRITEUP l.89) was exactly this: "a closed-loop A/B on phases completed … privileged checker as an observer".
4. **Gate predicates restricted to the locked vocabulary** (`open`, `inside`, `ontop`, oracle `grasped`). The checker path used goal-q for placements.
5. **RQ1/RQ2.**
   - A **task-independent**, object-argument-conditioned predicate model. `phase_done` is one ridge per (task, phase) and cannot transfer to unseen tasks.
   - Its comparison against `phase_done` and the hold rule **against the same privileged ground truth**.

### 5.3 Contradictions to resolve (reported, not acted on)

| # | Where | Contradiction | Suggested resolution (your decision) |
|---|---|---|---|
| C1 | Anchor §4.5, §5.1; `existing_vs_proposed.md` §1 (my 2026-11-29 audit) | "0/394 with oracle phase labels" was attributed to a mechanism that "does not know the physical outcome". It was an outcome-gated sequencer with a timer. That audit also said the planner, detector and timer "are not on koa". They are, in remote branches, except the `detector_sequence` runner and `phase_planner.py`. | Restate 0/394 as "outcome-gated sequencing does not rescue full tasks" and treat stop condition 1 as *partially* met (§5.1). Keep Stage 1 only as the *controlled* comparison of §5.2. |
| C2 | Anchor §6, Arm A "End-of-phase detector and timer" | The shipped advancement is **timer + 1 s hold**. The end-of-phase detector (`phase_done`) was never wired in or run in closed loop. | Define Arm A as the submission PhasePlanner. Optionally add `phase_done` as a separate arm (A2). |
| C3 | Anchor §6 integration | The submission planner runs server-side without sim state. The oracle needs privileged state, which only the client-side `eval.py` harness (`FixedPhase`, `--subtask_source prompt`) has. | Run all Stage 1 arms in the client-side harness, with the timer/hold rule re-implemented there (it needs proprio only). Otherwise arms differ in harness. |
| C4 | User brief: "3,830 follower rollouts" | Not found in any local record. `phase_done` used **3,777 sampled** of 15,233 usable single-phase rollouts, with **784** in validation. | Confirm the source of 3,830 (possibly the HG-DAgger preprint). |
| C5 | `minimal_experiment.md` (retry arm) vs anchor §2D / §12 (no retry controller) | The earlier design used an "open gripper + re-attempt" retry. The anchor supersedes it with hold-only. | No change, noted for consistency. |
