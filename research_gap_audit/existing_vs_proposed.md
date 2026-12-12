# Existing recovery mechanisms vs the proposed predicate checkpoint

**Question.** What does a predicate-based physical-state checkpoint add beyond the system the team already has?

## Evidence tags

| Tag | Meaning |
|---|---|
| **[code]** | Verified in a local source file (path:line; re-extract with `scripts/run_collect_evidence.sh`) |
| **[notes]** | Team notes, `BEHAVIOR-1K-lukas-dagger-testing/challenge_experiments/BEHAVIOR_2026_NOTES.md` (last dated section 2026-09-28) |
| **[paper]** | The 2025 1st-place paper or the 2026 HG-DAgger preprint, **as summarised by the user on 2026-11-29**. Neither PDF is on koa, so the figures were **not** checked against the papers. |
| **[hyp]** | Needs a simulator run |

**Scope limit [code].**
- The phase planner, end-of-phase detector, scripted per-skill recoverers and pt50 takeovers described in the
  HG-DAgger preprint are **not present in any local tree**. The local HG-DAgger snapshot ends 2026-09-28
  (`evidence/absence_check.txt`).
- Statements about their internals are therefore [paper]. Where the paper summary is silent, the cell says
  "not stated".

## 1. Side-by-side

| Mechanism | What it observes | Decision it makes | Knows the physical outcome? | Action after the decision | Demonstrated limitation |
|---|---|---|---|---|---|
| **System 2 stage tracking** (2025 winner) | Policy-side stage estimate; majority vote over predictions | Which stage the policy is in; detects skipped stages; rolls back | **No.** Stage is inferred from appearance/policy output, not from sim state | Advance, skip or roll back the *stage label* | [paper] Not stated separately from the overall system |
| **Gripper-opening correction rule** (2025 winner) | Gripper closure, i.e. a closure judged "unexpected" | Open the gripper | **Partially.** It knows the fingers closed. It does not know whether an object is attached, or which one. | **Reset** of the gripper only. The policy then re-attempts by itself. | [paper] ≈2.2× Q-score, but on a 13-task, 39-episode subset only |
| **Phase classifier + end-of-phase detector + timer fallback** (HG-DAgger) | Images/policy features → phase; separate per-phase end detector; timer | When the current phase is over → **advance** | **No.** Even with **oracle** phase labels, 0 tasks completed in 394 new-task rollouts. Recognising the phase is not the bottleneck. | Advance. The timer advances regardless of outcome. | [paper] Oracle phases → 0/394 completed tasks |
| **Privileged per-skill recoverers** (HG-DAgger) | Privileged sim state (object poses etc.) | After a failed phase, run a scripted skill controller | **Yes** (privileged) | **Retry** the skill with a scripted controller | [paper] 1,901 of 3,736 failed picks recovered (51%). [notes / Oct-8 discussion] needed task-specific tuning (rim grasp for trash cans; mousetrap planning failed 25/31); the team moved to manual recovery. Cannot ship (privileged). |
| **pt50 takeover** (HG-DAgger) | Same observations as the policy | Hand the failing phase to the pt50 checkpoint | **No** explicit outcome check | **Retry** with a different policy | [paper] Not stated in the summary |
| **Auto phase oracle** (local, measurement only) | Privileged: q, plus categories of objects in `_ag_obj_in_hand` | Which phase *label* to send in `obs["subtask"]` | **Yes** for grasp (constraint) and goal predicates | **Neither retry nor gate.** It only relabels the prompt. | [code] `quest_teleop/auto_phase_oracle.py:30-62`, `145-165`; one task only. [notes:1900-1904] rule oracle q=0.083 vs task-only 0.333: the rule merged approach and grasp into "move to the can", and the policy hovered 100–125 s per can. |
| **Recover mode / harvest** (local) | Reviewer `failure_mark.json` or q-stall | Where to resume a failed rollout for a human (or policy) correction | Human judgment | Human **retry** recorded as DAgger data | [code] `OmniGibson/omnigibson/eval/eval.py:210-277` (dagger tree) |
| **Proposed: predicate checkpoint** | A physical predicate on the *target* object at the phase boundary: `grasped(arm, X)` first, then `ontop` / `inside` / `open`. Three estimators: oracle, proprioception, learned vision. | **Gate advancement.** Allow pick→next only if the predicate holds; otherwise trigger a bounded retry. | **Yes**, by construction for the oracle; *estimated* for proprioception and vision | Retry (bounded), then advance | Untested; this is the experiment |

## 2. What the proposal adds (and what it does not)

1. **Outcome-conditioned advancement. This is the core addition.**
   - Every existing *advancing* mechanism advances on time, on appearance, or on phase-end detection: stage
     tracking, the end-of-phase detector, the timer.
   - None conditions the transition on whether the manipulation *happened*.
   - The oracle-phase result (0/394) says that knowing *which* phase you are in is not enough. The open question is
     whether *refusing to leave a pick phase that did not physically succeed* changes what happens next.
2. **Object identity.**
   - The gripper rule reacts to closure. It cannot tell three cases apart:
     - closed on nothing;
     - closed on the wrong object;
     - closed on the right object without attachment.
   - `grasped(arm, X)` can [code: `robot._ag_obj_in_hand[arm]` is the attached object; see
     `../grasp_mechanics_audit/grasp_lifecycle.md` §2].
   - Proprioception alone cannot tell them apart either (`unresolved_grasp_questions.md` §2).
3. **A shippable verifier.**
   - The privileged recoverers and the auto oracle use sim state, so they are measurement only.
   - The proposal's research contribution is the gap between three verifiers: oracle → proprioception → learned
     vision.
   - Swapping the verifier keeps the decision rule fixed, so the gap can be measured.
4. **What it is *not*.**
   - It is **not** a new recovery controller. The retry action should be the *existing* correction (open the
     gripper and let the policy re-attempt), so that the experiment isolates *knowledge of the outcome* from
     *recovery skill*.
   - It is **not** a new phase recogniser, and it does not touch the end-of-phase detector.
   - It is **not** a labeller. The auto-oracle result shows that feeding grasp state back as a *prompt label* can
     hurt. The checkpoint gates control flow instead of rewriting the instruction.

## 3. Why the sim makes "grasped" a clean checkpoint [code]

- **No breakage.** The assisted-grasp joint has no break force or torque, and no drift-based release exists. Once
  attached, an object stays attached until the gripper command clips to +1.0, a state load, an explicit release
  call, or a controller reload (`../grasp_mechanics_audit/grasp_lifecycle.md` §3–4).
- **What that means for the predicate.** `grasped(target)` true at the end of a pick phase stays true through the
  carry, unless the *policy* opens the gripper.
- **Consequences:**
  - "Slip" and "drop under load" are not sim failure modes. A post-pick drop is a *commanded* release.
  - A checkpoint at pick end is a sufficient attachment check for the carry. It is **not** a sufficient check for
    the *grasp pose*. The `turning_on_radio` "grasped with the button facing away" failure
    ([notes:140-142]) passes `grasped` and still fails downstream.
