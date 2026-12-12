# Brief F: Conclusion and Future Work

**Run after E.**

## Goal
Half a page: restate the answer to the research question with its main caveat, then give concrete next steps that
follow from what failed.

## Rubric requirement
"Conclusion and Future Work."

## Read first
1. The finished `sections/04_results.tex`.
2. `../01_PROJECT_RECAP.md` section 4.
3. `03_paper_skeleton/sections/05_conclusion.tex`.

## Must contain
1. **One-sentence answer.** Yes under simulator-pose crops: the classifier closes most of the gap on five `inside`
   tasks, and the gain grows with K.
2. **The main caveat.** Image-free geometry from the same poses does as well. The open problem is getting the right
   crops without the simulator.
3. **Detector conclusion.** At the pre-chosen threshold the gain is no longer distinguishable from 0. Where a post hoc threshold restores it, detection alone often does as well (fact sheet I).
4. **Future work, each item tied to an observed failure:**
   - Localization that knows when an object is absent and tracks identical instances. Cause: shared crops for
     identical cans; the detector fires on almost every frame at τ = 0.01 (fact sheet I).
   - Better views or active viewing for state predicates. Cause: radio.
   - A policy with nonzero success on reserved tasks, to test unseen-task selection. Cause: books and dishes score
     q = 0.
   - Using the estimate in the loop (retry or stop decisions). This links to the Phase 1 stopping failure.
   - Carrying over last-layer fine-tuning. Cause: it helped OPEN in Phase 1 (status D).

## Explore further
For each future-work item, find one recent paper that attempts it and cite it (for example object tracking with
open-vocabulary detectors, or active perception for state estimation). Add the papers to `refs.bib` with verified IDs.

## Pitfalls
- No new results in the conclusion.
- Future work must be specific: name the failure each item addresses.

## Deliverable
`sections/05_conclusion.tex` and any new bib entries.
