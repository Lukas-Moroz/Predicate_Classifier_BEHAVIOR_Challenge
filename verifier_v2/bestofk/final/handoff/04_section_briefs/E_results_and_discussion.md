# Brief E: Results and Discussion

**Run after C and D**, so the terms match.

## Goal
Present the results and explain what worked, what did not, and why. This is the section graders weigh most.
Length: about 2–3 pages including tables and figures.

## Rubric requirement
"Results and Discussion: what worked, what did not, and why."

## Read first
1. `../00_README.md`.
2. All of `../02_RESULTS_FACTSHEET.md`.
3. `../01_PROJECT_RECAP.md` sections 4–5.
4. `03_paper_skeleton/sections/04_results.tex`. Main, K-curve, controls and atoms are drafted; the discussion is a
   TODO; the detector subsection is drafted from fact sheet section I.

## Facts you can use
Everything in fact sheet sections B–E (status P/S) and G (status X: label it as preliminary). Key points:
- **Main result.** All five `inside` tasks beat Random with 95% CIs excluding 0. Gains run from `\LunchDiff` to
  `\ToysDiff`; gap closed from `\LunchGap` to `\TrashGap`.
- **Gain grows with K.**
- **Geometry ≈ classifier.** The 2D box rule is never more than 0.02 below the classifier and better on lunch box.
- **Visibility alone is weak.** Its CI includes 0 on 3 of 5 tasks.
- **Pre-registered rule.** The gain shrinks; sorting and collecting are no longer distinguishable from 0.
- **Radio = 0.** End-call recall is 0.00.
- **Collecting.** Recall 0.90 but specificity 0.69.

## Explore further (analysis an agent can do from the frozen outputs, if it has KOA access)
1. **Why radio fails.** Show or describe the distribution of final-frame classifier scores for radios that ended on
   vs off (`final/scored/oracle_*`; per-frame scores).
   - One figure or two numbers would make the explanation concrete.
   - Label it exploratory.
2. **Why collecting has low specificity.** Which atoms produce the false positives (items near but not in the
   bookcase)? Use `atoms.parquet` from `controls.py --atoms`.
3. **Failure examples.** 1–2 crop images: a can held at the bin rim, a lunch-box atom unseen at the end.
   - Phase 1 contact sheets exist in `verifier_v2/report/figs/failures/`.
   - Only use images whose provenance you can state.
4. **Discussion structure:**
   1. What worked, and why: within-scene ranking needs only relative scores; `inside` is visible in crops.
   2. What did not, and why: radio; the post hoc rule; geometry being as good; no held-out task.
   3. The Phase 1 link: good ranking, poor threshold transfer, which is why Best-of-K is the right use.
5. **Limitations paragraph:**
   - oracle localization;
   - post hoc frame rule;
   - seen tasks (new scenes and attempts);
   - one policy;
   - 10–20 scenes per task;
   - two tasks selected because the policy made progress.

## Pitfalls
- Write "the classifier recovers the ranking from pixels", **not** "the classifier adds information beyond the poses".
  The geometry control rules the second reading out.
- Radio's 75% best-pick rate is ties, not skill. Say so or leave it out.
- Any new number you compute is exploratory. Report its source file and the exact command in the hand-back note; do
  not add it to `numbers.tex`.
- **Detector subsection:**
  - Keep τ = 0.01 as the headline.
  - Label the sweep post hoc.
  - On lunch box and collecting a classifier-free control matches the classifier at τ = 0.3. Say so.
  - Do not use the 79–100% / 21–87% frame figures unless you recompute them (fact sheet I).
  - Explore further: recompute, from the frozen detector tables, the share of frames where both nouns are detected
    versus truly visible, at τ = 0.01 and τ = 0.3. That would give the mechanism a number.

## Deliverable
- `sections/04_results.tex`.
- Any new figure as PDF, with the script that made it.
- A hand-back note listing every new number with its source and status.
