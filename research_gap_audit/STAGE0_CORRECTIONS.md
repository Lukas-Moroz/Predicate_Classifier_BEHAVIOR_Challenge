# Stage 0 corrections to RESEARCH_ANCHOR.md v1.0

Claude Code, 2026-11-30. This file records what the verified Stage 0 evidence changes in the anchor. It does not modify `RESEARCH_ANCHOR.md`, and it introduces no new experiments.

**Evidence base.**
- `ORACLE_SWITCH_AUDIT.md` (Workstream 1, WS1).
- `STAGE0_DATA_AVAILABILITY.md` (Workstream 3, WS3).
- Line-numbered excerpts in `stage0/evidence/ws1_source_excerpts.txt`, taken from pinned commits `f93a3459e`, `c90176688` and `f15b93a9e`.

**Tags.** These are the same as in those documents:
- **[code]**: source read at a pinned commit.
- **[record]**: a committed team record that I did not re-derive.
- **[schema]**: the team's description of bucket files.
- **[unestablished]**: no evidence available.

## 1. Discovery: `detector_sequence` already tested privileged outcome-gated advancement

The `fleet/e2e` runs used `--resume_labels detector_sequence` [schema, record]:
- Each demo phase label was **held** until one of two privileged signals confirmed it:
  - the reviewed skill detector;
  - `PhaseChecker`.
- If neither confirmed it, a **per-phase timer** advanced the label.
- Each rollout started at step 0 of a held-out demo, with `--time_warp 2` and the official 1.5× budget.

This is a gate with a timer fallback, not relabeling. The anchor's assumption (§5.1) that it might be the same as `AutoPhaseOracle` is wrong:
- `AutoPhaseOracle` rewrites `obs["subtask"]` from (q, held) on every step and never blocks advancement [code].

What actually confirmed phases in `c_gp1k_999` (`results/rollout_pace.json`) [record]:
- `PhaseChecker` closed 372 phases. For place phases its rule is **goal-q increased**, not a per-object `inside`/`ontop` [code].
- The reviewed detector closed only 22. It is the closest existing analogue of our oracle: it checks BDDL `Inside`/`OnTop`/`Open` relation AND `held = False` [code].

Still **[unestablished]**:
- the timer's duration;
- checker vs detector priority;
- the `detector_sequence` source code, which is in none of the 230 remote branches.

## 2. Corrected interpretation of 0/394

| Anchor v1.0 reading (§4.5, §5.1) | Corrected reading |
|---|---|
| "394 oracle-label rollouts", from a mechanism that "does not know the physical outcome" (`existing_vs_proposed.md` §1) | 394 end-to-end rollouts under a **privileged outcome-gated sequencer with timer fallback**. 0 successes; mean Q 0.010–0.017 [record]. |

What 0/394 does show:
- Gating labels on privileged completion does **not** rescue full tasks from step 0.
- The team concluded at the time (exp 29 l.70-73; WRITEUP l.5): "the follower, not the phase label, limits the score."
- The September short-horizon probes point the same way [record, notes l.2199-2205]. That was the oracle sequencer with no timer, 48 starts, 120 s:
  - it chained about 1.9–2.0 phases per start;
  - it reached +0.104 Δq, against +0.215 for pt50 task-only.

What 0/394 does **not** show:
- **No comparison arm.** There was no timer-only arm and no sham on the same starts.
- **Hold rule not tested.** The hold was unbounded, not one extra window.
- **Wrong metric.** The only outcome was task success / Q, which sat at the floor. Per-phase `phase_checks` exist for the gated arm only.
- **The gates were mostly not the locked vocabulary.** 372 of the 394 confirmed completions came from `PhaseChecker`. Its rules are base distance and speed for move phases, AG held for pick phases, and goal-q increase for place phases. Only 22 came from the vocabulary-level reviewed detector. Only 23 of the 394 completed phases were place phases (exp 06 l.60).

So it is a negative result for "gating rescues whole tasks". It is not a test of RQ3 as the anchor defines it.

## 3. Actual shipped planner behavior

These facts come from team records only. The source of `openpi-comet-b1k/.../phase_planner.py` (`05986c1`) is not on koa.

Submission `PhasePlanner` (`phase_detector_47/notes/working-log.md:27-28`; exp 29 Arm A; `phase_done/README.md:14-18`) [record]:
- **Phase sequence.** Fixed per task, from `new50_phase_plans.json`, which uses one source demo per task.
- **Advancement.** The planner moves on at whichever comes first:
  - a **timer** at `pace × dur_q90_s`, with pace 1.0;
  - a **1 s proprio hold**: the robot moved, then stayed still for 1 s, with the demo p10 duration as the minimum dwell.
- **No learned model and no physical-state check.** The team describes it as "untuned, not validated closed loop".
- **Runs server-side**, with no simulator state.

`phase_done`, the "end-of-phase detector" [record]:
- A per-(task, phase) ridge model on frozen SigLIP.
- Evaluated **offline only**, on single-phase rollouts: 73.0% on-time switches and 34.2% wrong switches.
- **Never wired into the policy server, and never run in closed loop.**

## 4. Previously tested vs remaining gap

| Mechanism | Previously tested? | Where |
|---|---|---|
| Privileged relabeling | Yes | `AutoPhaseOracle` (trash only, q 0.083 vs 0.333); `StateReplanner` |
| Privileged gate, no timer, short horizon | Yes, but compared against a *different policy* | Sept sequencer probes (n = 48) |
| Privileged gate + timer, full task | Yes, 0/394 | `fleet/e2e` `detector_sequence` |
| Composite place check (relation AND NOT held) and grasp check (AG held, lift, dwell) | Implemented and reviewed on demos | `skill_detectors.py` |
| Learned visual phase-done detector | Offline only | `phase_done` |
| Retry by rollback (non-privileged) | Closed loop, Q = 0 in both arms, 12 rollouts | exp 29 |

**Still untested: the remaining gap.**
1. **Controlled comparison.** Oracle gate vs existing advancement (timer + 1 s hold) vs matched-rate sham, with the same follower, prompts and budget, on identical restored snapshots.
2. **Bounded hold.** Exactly one extra execution window, then advance.
3. **Phase-level outcomes.** Next-phase and short-chain success as the primary outcome, measured in **every** arm by the privileged detector acting as a shadow observer.
4. **Vocabulary-only gates.** Gates restricted to the locked vocabulary (`open`, `inside`, `ontop` + oracle `grasped`), instead of goal-q.
5. **RQ1/RQ2.** A task-independent, object-argument-conditioned predicate model, compared against `phase_done` and the hold rule on the same privileged ground truth.

**Stop condition 1 (§11) is partially triggered.** Outcome-gated advancement has been run. Only items 1–5 above remain.

## 5. Corrected counts

| Quantity | Value | Tag | Note |
|---|---|---|---|
| `fleet/e2e` rollouts | **394 = 198 (`c_gp1k_999`, 2026-10-14) + 196 (`instr100_35k_54999`, 2026-10-15)** | schema + record | 0 successes |
| Phase records, `c_gp1k_999` only | 659 | record | No phase breakdown is available locally for the 196 follower rollouts |
| … closed by checker / timer / detector | 372 / 65 / 22 | record | |
| … already satisfied / not applicable | 2 / 1 | record | |
| … no completion (≈ 1 per rollout, stalled at budget) | 197 | record | 659 − 462 |
| Completed phases used for the pace analysis | **394 = 372 + 22 phases** | record | **Not the same 394.** This counts phases in 198 rollouts, not rollouts (exp 06 l.53). |
| Single-phase follower rollouts usable for `phase_done` | 15,233 | record | |
| … sampled for training/validation | 3,777 | record | |
| … validation | 784 (381 successful, 403 stuck) | record | |
| "3,830 follower rollouts" (user brief) | Found in no local record | unestablished | Source still to be confirmed |

## 6. Anchor v1.0 statements now outdated

| Anchor location | Statement | Status |
|---|---|---|
| §4.5 | "The main conclusion remains that the proposal adds outcome-conditioned phase advancement" | **Outdated.** Outcome-conditioned advancement was already run (§1 above). The addition is the gap listed in §4 above. |
| §4.5 / `existing_vs_proposed.md` | The planner, detector and timer "are not on koa" | **Partly wrong.** They are in remote branches. Missing: the `detector_sequence` runner and `phase_planner.py`. |
| §5.1 | "we must establish whether the `fleet/e2e/` experiment used the same mechanism" | **Resolved: it did not.** It was a gate + timer. |
| §5.1 | "The 394 oracle-label rollouts…" | **Mislabelled.** They were gated-sequencer rollouts (§2 above). |
| §5.3 | "At actual phase decision points, compare the end-of-phase detector against simulator ground truth" | **Premise outdated.** The deployed decision points come from timer + hold, and the end-of-phase detector was never deployed. Only offline single-phase data exists, in the bucket, not on koa. |
| §5.3 | "Check whether privileged phase-success labels already exist in the follower rollout records" | **Answered: yes,** as `detector_outcome` + `detector.jsonl.gz`. They are in GCS only, and koa has no `gsutil`. |
| §6, Arm A | "End-of-phase detector and timer" | **Outdated.** The shipped mechanism is timer + 1 s proprio hold. `phase_done` could only be an optional, separate arm. |
| §6 (implicit) | Arms run in the existing pipeline | **Constraint.** The submission planner runs server-side without simulator state. The oracle needs the client-side `eval.py` harness, so all arms must run there to share one harness. |
| §10, Stage 5 | Comparison against the "existing detector" | **Ambiguous.** Define it as the shipped timer + hold, with `phase_done` optional. |
| §11, item 1 | Stop condition 1 | **Partially triggered** (§4 above). |

Sections 4.6–4.7, 7 and 8 (Codex's training work) are not assessed here.
