# Thursday 2026-12-03 — slide outline (draft)

Talk length assumption: ~10 min, 8 slides. `[[...]]` = fill in when the GPU job finishes; delete the slide if it doesn't.
Every number below has a source file; keep the source in speaker notes.

---

## 1. Title
**Visual Verification of Physical State Predicates for Long-Horizon Robot Tasks**
Lukas Moroz — ICS 691C

## 2. The problem
- BEHAVIOR-1K: 100 long-horizon household tasks in simulation; goals are written in BDDL, e.g. `open(fridge)`, `inside(tupperware, fridge)`.
- The simulator can check these directly. A real robot can't: it only has cameras.
- The 2025 winning system (arXiv 2512.06951) tracks *which stage it's in* from demonstration progress, not *whether the stage's effect happened*. Failure recovery was a named weakness.
- **Question:** can a robot *see* whether a step's physical outcome is true?

## 3. Idea
- Diagram: `"open the fridge door"` → `open(fridge)` → "the fridge is open" + image crop → frozen SigLIP (image + text) → small head → P(true).
- One shared model; the query changes, not the weights. `not open` = 1 − P(open).
- Labels come free from the simulator during training; none needed at runtime.

## 4. What I learned first (prior evidence)
- The team already tried advancing steps only when the simulator confirmed completion: **0 successes in 394 full-task rollouts**. Their conclusion: the robot policy, not step timing, is the bottleneck.
  Source: `research_gap_audit/STAGE0_CORRECTIONS.md`, `STAGE1_REFRAME.md`.
- Implication: a verifier is only useful if it is accurate *and* the policy can retry. So I separated the questions and focus on **perception first**.

## 5. Pilot: one cabinet, one task (task 0008, 10 episodes)
Held-out test, door-skill frames (3,188 frames, 3 episodes). Source: `predicate_training_pilot/experiments/siglip_open_v1/REPORT.md`.

| Method | Balanced acc. |
|---|---|
| Always "open" | 0.500 |
| CNN on 128×128 images | 0.500 |
| Elapsed time | 0.816 |
| Task phase | 0.943 |
| Frozen SigLIP + head (crop) | [[...]] |

- Lesson: on a single task, *knowing the phase* already predicts the door state. A model can look accurate without looking at the door.
- The 5% BDDL threshold is ~5.5° of door swing: a tiny visual change.

## 6. Fix: evaluate on tasks the model never saw
- Multi-task `open` dataset from public BEHAVIOR demos: [[N tasks, categories, scenes]].
- Labels: OmniGibson `Open` rule applied to recorded joint angles (no replay needed).
- Split by whole episode; one whole task held out. Phase-based shortcuts can't transfer.
- Crops are simulator-projected → upper bound on grounding (stated explicitly).

## 7. Results [[only if the GPU job finished]]
| Method | Seen tasks (test episodes) | Held-out task |
|---|---|---|
| Elapsed time | [[ ]] | [[ ]] |
| Zero-shot SigLIP ("open" vs "closed") | [[ ]] | [[ ]] |
| Linear head | [[ ]] | [[ ]] |
| Shared MLP verifier | [[ ]] | [[ ]] |

If not finished: show the pipeline + dataset counts and say results go in the paper.

## 8. Limitations and next steps
- Oracle crops; no non-privileged object detection yet.
- Demos are successful executions → few "half-done" states. Next: failure states.
- `inside` / `ontop` need simulator replay (contact physics, version mismatch).
- Closed loop: use the verifier as an observer on π0.5 rollouts, flag false advances.
