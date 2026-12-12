# Brief A: Abstract

**Run this last**, after sections B–F exist.

## Goal
Write a 150–250 word abstract. A reader should be able to tell from it what was done, what was found, and how much
to trust it.

## Rubric requirement
An "Abstract" section. The three sample reports each use one paragraph covering problem, approach, data, key
quantitative result and takeaway.

## Read first
1. `../00_README.md` (rules).
2. `../02_RESULTS_FACTSHEET.md` sections A–C.
3. The finished `sections/01`–`05`.
4. Starting draft: `03_paper_skeleton/sections/00_abstract.tex`.

## Must contain
1. **The problem.** Best-of-K selection needs a verifier that works without simulator success signals.
2. **The approach.** A demonstration-trained predicate classifier (frozen SigLIP + MLP) estimates the benchmark's
   partial-progress score q from camera frames.
3. **The data.** A π0.5 policy on six BEHAVIOR-1K tasks, 3 attempts per scene, 344 episodes (`\NEpisodes`).
4. **The main number.** +0.09 to +0.18 q over Random (`\LunchDiff` to `\ToysDiff`), closing 59–100% of the gap
   (`\LunchGap`–`\TrashGap`), with simulator-pose crops, on all five `inside` tasks.
5. **The honest caveat.** Image-free 2D geometry does as well; radio fails; the frame rule is post hoc.
6. **The detector result** (fact sheet I). At the pre-chosen τ the gain is no longer distinguishable from 0. The post hoc τ = 0.3 restores part of it; on 2 of 4 tasks a classifier-free control does as well.

## Pitfalls
- Do not say "the classifier verifies success". It estimates a graded score and ranks attempts.
- Do not drop the geometry caveat to make the abstract sound stronger.
- Use the macros; do not type numbers.

## Deliverable
The finished `sections/00_abstract.tex` and a word count.
