# Brief B: Introduction and literature

## Goal
Write the Introduction: the problem, why it matters, the literature, and this project's contributions.
Length: about 1–1.5 pages including the related-work subsection.

## Rubric requirement
"Introduction: the problem, its motivation, and the literature." The course puts the literature review inside the
Introduction, as in the Zhang and Wen samples. A separate Related Work section is not needed.

## Read first
1. `../00_README.md`.
2. `../01_PROJECT_RECAP.md` sections 1–3.
3. The starting draft, `03_paper_skeleton/sections/01_introduction.tex`. Its prose is usable as is; improve it, do
   not restart.
4. `03_paper_skeleton/refs.bib`.

## Facts you can use
- π0 / π0.5 succeed only part of the time on long household tasks. Our π0.5 checkpoint has success rate 0–0.30 on
  the six tasks (fact sheet A).
- BEHAVIOR-1K specifies goals in BDDL as conjunctions of predicates. The benchmark's partial score q counts goal
  atoms made true.
- Phase 1 motivation (fact sheet H, status D): a demonstration-trained verifier ranks predicate states well
  (AUROC 0.77–0.94), but thresholds do not transfer across tasks. Ranking attempts within a scene avoids that problem.

## Explore further (the agent's research job)
1. **Literature, 4 clusters.** For each cluster find 2–4 primary sources, read the abstract or relevant section, and
   write one sentence on how our work differs:
   - verifiers and best-of-N / repeated sampling in LLMs: Cobbe 2021, Lightman 2023, Brown 2024 "Large Language
     Monkeys";
   - test-time selection and steering for robot policies: RoboMonkey (Kwok 2025), V-GPS (Nakamoto 2024), and others;
   - success detection and learned rewards: Du 2023 success detectors, Inner Monologue, LIV, VIP, RoboVQA, VLM-as-reward
     papers, runtime failure monitors (Agia 2024);
   - open-vocabulary grounding and VL features: OWLv2, SigLIP, CLIP; optionally Grounding DINO / SAM.
2. **Verify the three `refs.bib` entries marked VERIFY:** π0.5, RoboMonkey, Agia et al. Check authors, venue and arXiv
   ID.
3. **Find the right citation for openpi-comet**, the π0.5 checkpoint `pi05-b1kpt50-cs32` used in the BEHAVIOR
   challenge. It is a GitHub repo or report; cite it as `@misc` with URL and date.
4. Optional: the 2025 BEHAVIOR challenge. Does it report baseline success rates we can contrast with ours?

## Pitfalls
- No claim about another paper without reading at least its abstract. Add a DOI or arXiv ID to every new bib entry.
- Do not over-claim novelty ("first to …") unless you searched for it and say how.
- The detector bullet must say "no longer distinguishable from zero at the pre-chosen threshold". Do not call the τ = 0.3 recovery a contribution; it is post hoc.
- Keep the contributions list consistent with what Results actually shows (fact sheet B–E).

## Deliverable
- `sections/01_introduction.tex`.
- The new or verified `refs.bib` entries.
- A hand-back note listing each new citation with one line on why it is relevant, and any citation you could not
  verify.
