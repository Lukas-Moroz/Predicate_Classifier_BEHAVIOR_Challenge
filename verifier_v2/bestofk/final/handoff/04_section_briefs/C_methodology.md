# Brief C: Methodology

## Goal
Explain the approach and why it suits the problem, the data pipeline, and the model and algorithms. A reader should
be able to re-implement it. Length: about 1.5–2 pages, plus one pipeline figure.

## Rubric requirement
"Methodology: the approach and why it suits, the data pipeline, models and algorithms."

## Read first
1. `../00_README.md`.
2. `../01_PROJECT_RECAP.md` sections 2–3.
3. `03_paper_skeleton/sections/02_methodology.tex`. The setup, classifier, localization and frames-to-q parts are
   drafted; the "why it suits" and data-pipeline parts are TODOs.
4. Fact sheet section F.

## Facts you can use
- **Score q.** Equation (1) in the draft. The evaluator's `q_score.final` is the ground truth.
- **Options.** Sorting has 27 ground options × 13 atoms; collecting has 2 × 7; the others have 1. Options are
  rebuilt from BDDL and verified against the evaluator on every episode.
- **Labels.**
  - Computed from recorded simulator state on demonstration frames.
  - Aligned so that state row f−2 labels camera frame f.
  - Object 3D boxes are projected into the head camera, and the crop is taken before encoder resizing.
  - Visibility, occlusion and near-threshold status are flags, not labels.
- **`inside` expansion.**
  - Labels were built for every development task with an `inside` goal.
  - Recording-era 3D models were unavailable for most tasks, so current assets (3.9.0) were used and every fallback
    was logged.
  - A task is kept only if every goal object ends inside a goal container on the demo's last frame.
- **Classifier.**
  - Frozen SigLIP so400m (primary, fixed before results) or base (secondary), image and text embeddings.
  - **One** MLP head shared by all 8 trained predicates; the predicate enters only through the text embedding
    (input = [img, txt, img⊙txt]).
  - so400m head: 256 hidden units, dropout 0.2, weight decay 0.01, 20 epochs.
  - base head: 256 hidden units, dropout 0.5, weight decay 1e-4, 20 epochs. It was selected separately; say so.
  - Implementation details (crop rule, start-call default, negated atoms, OWLv2 box choice) with file:line
    evidence: `05_review_answers/ANSWERS.md`.
  - 56 training tasks; `inside` labels on 40; 14 reserved tasks are excluded.
  - One threshold per predicate from pooled out-of-task predictions over 10 task-grouped folds.
- **Localization.**
  - Oracle: projected simulator boxes; an atom is visible when its objects project into the image.
  - Detector: OWLv2 at τ = 0.01, chosen on a grounding dev set beforehand. Identical instances (cans) share one crop.
- **Frame rules.**
  - Start call: majority over visible frames among the first 10.
  - Proposed end call: majority over the last 10 *visible* frames, OR visible and called satisfied on the final frame.
  - Pre-registered end call: majority over the last 10 *episode* frames, unseen = unsatisfied.
- **Selection.** Highest estimated q; ties split evenly.

## Explore further
1. **Make the pipeline figure** (TikZ, or draw.io exported to PDF) → `figs/pipeline.pdf`. Flow:
   demonstrations + simulator state → BDDL predicate labels → projected crops → SigLIP (frozen) + MLP → per-frame atom
   calls → start/end calls → estimated q per attempt → pick the best of K.
2. **Write a short "why this approach suits" argument, 3–5 sentences:**
   - BDDL decomposes success into atoms, and simulator state gives free labels.
   - One small head on frozen features serves all tasks.
   - Ranking within a scene sidesteps threshold transfer (Phase 1).
   - No rollout data are used, so the evaluation is not contaminated.
3. **Optional pseudo-code** (algorithm environment) for estimating q from frames and picking an attempt.
4. **Check the code if you have KOA access:**
   - `final/code/score_bok.py`, `goalopts.py`, `controls.py`;
   - the frame rules and the 50% box-overlap geometry rule as described here.

## Pitfalls
- Be precise about what is oracle (simulator poses) and what is learned (the classifier).
- Say clearly that the proposed rule was chosen after seeing the data.
- Do not describe fine-tuning as part of this method; it was a Phase 1 experiment only.
- No result numbers here, except dataset sizes from fact sheet F.

## Deliverable
- `sections/02_methodology.tex`.
- `figs/pipeline.pdf` with its source file.
- A hand-back note on anything in the code that disagrees with this description.
