# Minimal controlled experiment: does knowing the pick failed change the placement outcome?

Not launched. Tags as in `existing_vs_proposed.md`.

## Hypothesis

**H1.** Gating the pick→next transition on `grasped(arm, X)` improves the subsequent placement rate over the
existing correction. Both arms use the *same* retry action and budget, so any gain comes from *knowing the
outcome*, not from extra retries or time.

## Design

**Starting states.**
- Use harvested failed-pick snapshots from the HG-DAgger harvest, i.e. episode folders with `snapshots/` +
  `result.json` + `failure_mark.json`, where the mark's `phase` is a "pick up X …" label.
- Resume at **mark − 5 s**, the existing `--recover_mark_lead_s` default (`dagger:…/eval.py:162-164`, `262-268`).
  The follower then re-executes the pick from just before it failed.
- Restore with `rewind.restore(..., do_regrasp=False)`. The regrasp fallback fabricates grasps
  (`integration_gap.md` §4).

**Arms.** Every arm runs from the same snapshot, with the same follower checkpoint, the same seed, the same
planner / end-of-phase / timer stack, the same horizon H and the same retry budget R.

| Arm | Advancement rule out of the pick phase | Retry action when triggered |
|---|---|---|
| **A: existing** | end-of-phase detector or timer; the 2025-style gripper-opening rule active | that rule's own action |
| **A′: replicate of A** | as A, run twice | — (gives the noise floor) |
| **B: oracle checkpoint** | as A, **AND** `grasped(arm, X)` from `_ag_obj_in_hand` | the **same** action as A's rule: open (+1.0 exactly), `policy.reset()`, phase held at the pick label, follower re-attempts |
| **C: proprio checkpoint** | as B, with `grasped` estimated from 61-D finger tracking error (`unresolved_grasp_questions.md` §2) | same as B |
| **D: matched-rate sham** | as A, plus vetoes at random, matched to B's veto rate **and** timing distribution per task stratum | same as B |

- **Optional A0** (correction rule off) recalibrates the 2025 rule's effect on these snapshots. The 2.2× figure
  [paper] came from 13 tasks and 39 episodes.
- **Budget.** R = 2 retries per pick in every arm. The correction rule's own firings count against R in A. After R,
  advance as today. Horizon H is fixed in env steps *including* override steps (for example 90 s = 2,700 steps).

**Contrasts:**

| Contrast | Question it answers |
|---|---|
| B − A | Main effect of knowing the outcome |
| B − D | Knowledge vs merely re-trying more often |
| C − B | Shippable gap. Motivates a learned visual verifier only if it is large *and* concentrated in identity failures. |
| A − A′ | Noise floor of the paired design |

## Outcomes

- **Primary: placement success for X.** The follow-up literal for X holds at the end of H. That is the next
  annotated phase's target relation, e.g. `inside(X, trash_can)` or `ontop(X, Y)`. Evaluate it with the BDDL
  evaluator (`rewind.goal_checklist`, `dagger:…/rewind.py:204`) or the per-predicate check. It must be
  contact-enabled; see the prior audit's replay pitfall.
- **Secondary:**
  - attachment at the first end-of-phase firing;
  - **premature-advance rate** (advanced while `grasped` was false; logged in every arm by the oracle);
  - time to placement;
  - retries used;
  - Δq over H.
- **Harm:** for C, false vetoes (vetoed although the oracle says attached). For all arms, placements lost after a
  retry (a retry that broke a good state).
- **Free side-measures** (from oracle logging in every arm):
  - frequency of gripper commands in (0.9, 1.0) during intended releases ("silent non-release",
    `unresolved_grasp_questions.md` Q3);
  - frequency of the 9-step dwell being cut short by an early lift.

## Analysis

- **Paired by snapshot.** Use McNemar on placement success for B vs A, B vs D and C vs B, plus a paired bootstrap
  on Δq.
- **Where the effect can live.** B and A act identically until a veto, so B − A can only differ on snapshots where
  A advanced prematurely. Report the effect on that subset as well as overall. The overall number is diluted by
  construction.
- **Stratify by failure type at the mark,** labelled offline from oracle logs, never shown to the arms:
  - gripper never closed;
  - closed on empty;
  - one-finger;
  - wrong object;
  - attached but dwell cut short.

  Joint break is impossible in sim ([code], Q1), so it gets no stratum.
- **Size.**
  - Pilot: 50 snapshots × {A, A′, B, C, D}. This estimates discordance and the noise floor.
  - At an assumed 20% discordant pairs, detecting a 10-point placement gain (α = 0.05, power 0.8) needs about
    **150–200 snapshots**. Replace that assumption with the pilot's estimate before scaling.

## Controls and confounds

| Threat | Control |
|---|---|
| Different starting states | Same snapshot file per pair; `do_regrasp=False`; record `held_objects()` after restore and drop mismatches |
| Policy stochasticity | Same checkpoint; `seed_everything(DEFAULT_EVAL_SEED)` (`dagger:…/eval.py:646`); fix the server's sampling seed if exposed. A − A′ measures what is left. |
| Physics nondeterminism / settle | Same `settle_steps`; CPU dynamics (`gm.USE_GPU_DYNAMICS=False`, `dagger:…/evaluator.py:55`). A′ captures it. |
| Retry budget | Same R and the same retry action in A–D |
| Execution time | Same H counted in env steps including override steps. D consumes override steps at B's rate. |
| Planner desync (if the zero-planner-change guard is used) | Prefer the AND-term in the planner (`integration_gap.md` §2); log every veto |
| Controller-swap grasp drop | No controller swap in the retry; if unavoidable, use the 2-step AG guard |
| Phase-object ambiguity (category vs instance) | Match by category, accept any instance; log the matched instance |
| Code-version mismatch | Snapshots dumped by the same OmniGibson tree that evaluates them; note the dwell/freeze history (`grasp_lifecycle.md` §8) |
| Articulation "grasps" (handles) and objects over 10 kg | Exclude from the pick set (SphericalJoint, mass check) |
| Grasp pose wrong but attached (radio case) | Out of scope for `grasped`. Reported as "attached but placement failed", the motivation for later predicates. |

## Decision rule

| Result | Interpretation |
|---|---|
| B ≈ A (within the A − A′ noise) | Knowing the pick outcome does not change placement under this stack. Deprioritise the `grasped` checkpoint. |
| B > A and B > D | The value is the knowledge |
| ... and C ≈ B | Proprioception suffices for picks |
| ... and C ≪ B, with the gap concentrated in wrong-object / one-finger strata | This is the specific case for a learned visual verifier |
