# Integration gap: where a physical predicate check can stop premature phase advancement

Tags as in `existing_vs_proposed.md`. Paths prefixed `dagger:` are in
`/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-dagger-testing/`; unprefixed paths are in this repo.

## 1. The control path that exists locally [code]

```
Evaluator.step()                                   dagger:OmniGibson/omnigibson/eval/evaluator.py:262-272
  action = self.policy.forward(obs=self.obs)       <- every phase/intervention mechanism is a wrapper here
  env.step(action)
eval.py builds the wrapper chain                   dagger:OmniGibson/omnigibson/eval/eval.py:728-765, 807, 836
  FixedPhase / PhaseOracle / AutoPhaseOracle  -> set obs["subtask"], then base.forward(obs)
  InterventionPolicy (HG-DAgger gate)         -> may REPLACE the action (human), else base.forward
  ThinObsPolicy                               -> innermost, shrinks obs for the wire
WebsocketPolicy -> policy server (serve_b1k)       phase source chosen by --subtask_source {score, log, oracle, prompt}
```

There are two places a phase can come from:

| Who decides the phase | Mechanism | Can the client veto an advance? |
|---|---|---|
| **Server** (`--subtask_source score` / `log`) | The server scores candidates, smooths a belief, and conditions on the winner. The client only *sees* it afterwards through `policy.last_policy_info["subtask"]` (`dagger:…/evaluator.py:264-270`). | **No.** The transition has already been used for the action. |
| **Client** (`--subtask_source oracle` / `prompt`) | A client wrapper writes `obs["subtask"]` (`dagger:…/quest_teleop/phase_oracle.py:104`, `auto_phase_oracle.py:102`, `158`) | **Yes.** The label can be held before `base.forward` |

- **Requirement 1 [notes:2008-2014].** The team's direction ("phase-boundary hold": a follower that *stops* at
  phase end, with a planner that advances it) means advancement already sits outside the follower. The
  HG-DAgger-era planner must therefore supply the phase client-side, or at least outside the action model.
- **Assumption [paper/hyp].** The planner, the end-of-phase detector and the timer are not on koa. I assume they
  feed the follower the same way the local oracles do (`obs["subtask"]` with `oracle` / `prompt` serving). **Verify
  this against the HG-DAgger branch before implementing.**

## 2. The smallest integration point

The planner's **advance decision** gets one extra AND term. Today it advances on
`end_of_phase_detected or timer_expired`; the gated version becomes:

```
advance  =  (end_of_phase_detected or timer_expired)  and  predicate_ok(current_phase)
predicate_ok("pick up X ...")      = any(arm: grasped(arm, X))        # oracle | proprio | learned
predicate_ok(other skills)         = True                             # unchanged in the first study
```

On `not predicate_ok`, the phase is **held**, and a bounded retry is requested. The retry is the *existing*
correction (open and let the follower re-attempt), with an action-queue reset; see `unresolved_grasp_questions.md`
§4. When the budget is exhausted, advance as today. That keeps the timer's liveness guarantee.

**Why here and not elsewhere:**
- Inside the end-of-phase detector, it would change the detector. That is out of scope.
- Inside the server, the client cannot see sim state, and serving must stay non-privileged.
- As a *label rewrite* (the auto-oracle pattern), it is known to hurt when the label is wrong (notes:1900-1904).
  It also desynchronises the planner's internal pointer from what the follower is told.

**If the planner code cannot be edited**, a fallback needs zero planner changes:
- Insert a wrapper *between* the planner and the follower: `evaluator.policy = Planner(Guard(follower))`.
- `Guard.forward(obs)` compares `obs["subtask"]` with the previous label. On a pick→other transition with
  `not predicate_ok`, it rewrites the label back and starts the retry.
- Cost: the planner believes it advanced. Any planner logic that depends on its own pointer (skip detection,
  rollback, timers) then runs on a wrong state. Use this only for the pilot, and log every veto.

## 3. Pieces needed by `predicate_ok` (all already exist) [code]

| Need | Existing source |
|---|---|
| Target object from the phase string | Annotation verbs and objects. The local rule already maps categories with `_held_categories` (`dagger:…/auto_phase_oracle.py:30-41`). Codex's inventory shows annotation objects are sometimes **categories** (`comic_book`) and sometimes instances. Match by category, and accept any instance. |
| Oracle `grasped(arm, X)` | `robot._ag_obj_in_hand[arm]` / `robot.is_grasping(arm, candidate_obj=X)` (`OmniGibson/omnigibson/robots/robot.py:1957-1985`); `rewind.held_objects` (`dagger:…/rewind.py:185`) |
| Proprioceptive estimate | 61-D obs indices in `unresolved_grasp_questions.md` §2 |
| Retry actuation | Same wrapper slot as the HG-DAgger gate, which already *replaces* actions (`dagger:…/intervention.py:278-316`) |
| Chunk flush after an override | `B1KPolicyWrapper.reset()` drops the queued 32-step chunk (`openpi-comet-b1k/src/openpi/shared/eval_b1k_wrapper.py:94-96`); the gate does the same (`dagger:…/intervention.py:400`) |

## 4. Two integration traps already paid for by the team [code + notes]

1. **Controller swaps drop held objects.** Do not swap the arms to IK for the retry (as `swap_arms_to_ik` does).
   If you must, copy the 2-step `_disable_grasp_handling` guard (`dagger:…/intervention.py:359-371`). Otherwise
   the *other* arm's held object is released (`robot.py:846-848`).
2. **`rewind.restore(..., do_regrasp=True)` fabricates grasps.** Its fallback attaches the nearest task-relevant
   object within 12 cm, skipping the contact and two-finger checks (`dagger:…/rewind.py:88-150`). That is right for
   demo-derived states. **For failed-pick snapshots it would turn failures into successes.** Harvested snapshots are
   `og.sim.dump_state` dumps whose AG state survives a restore (`dagger:…/rewind.py:12-16`, verified by the team on
   2026-09-21). Restore them with `do_regrasp=False`.
