# Brief D: Experiments and Evaluation

## Goal
Describe the experiments, the benchmark, the metrics and the evaluation method clearly enough that every number in
Results has a defined origin. Length: about 1–1.5 pages.

## Rubric requirement
"Experiments and Evaluation: the experiments, benchmarks, metrics and evaluation method."

## Read first
1. `../00_README.md`.
2. Fact sheet sections A–E, including the status codes.
3. `03_paper_skeleton/sections/03_experiments.tex`. The benchmark, tasks, data table, arms and statistics are
   drafted; the experiment list is a TODO.

## Facts you can use
- **Benchmark.** BEHAVIOR-1K in OmniGibson, challenge evaluation harness, public_test instances 301–320.
- **Policy.** openpi-comet π0.5 `pi05-b1kpt50-cs32`, replanning every 32 steps.
- **Tasks.** Six tasks; the data table is `tables/data.tex`.
  - Two tasks (sorting, collecting) were chosen from 10 piloted `inside` tasks because the policy made progress on
    them.
  - Lunch box and trash have a 4th attempt per scene.
- **Arms.** Random, Classifier, Perfect.
- **Metrics.**
  - Primary: Classifier − Random.
  - Also: gap closed, best-pick rate.
  - Secondary: atom-level accuracy, recall and specificity at the end of the episode.
- **Statistics.**
  - First 3 attempts by start time.
  - 95% percentile bootstrap over scenes, 10,000 resamples, seed 0, paired.
- **Experiments.**
  - E1: main best-of-3.
  - E2: K-curve over all K-subsets, K = 1..4.
  - E3: controls on identical frames (visibility only, 2D box geometry with ≥ 50% overlap, base encoder,
    pre-registered rule).
  - E4: atom accuracy.
  - E5: detector crops, method only for now.
- **Pre-specified vs post hoc:**
  - Pre-specified: so400m primary, base secondary; pre-registered rule; τ = 0.01.
  - Post hoc: the proposed end rule; τ = 0.1, 0.2 and 0.3.

## Explore further
1. **A table or list of experiments E1–E5.** For each: the question, the comparison, the data subset and the status
   (P/S/H).
2. **Justify the metric choices:**
   - Why q rather than binary success: success is 0 on 3 of 6 tasks, so success cannot discriminate.
   - Why gap closed: it normalizes by how much there was to gain.
   - Why bootstrap over scenes: attempts within a scene are dependent.
3. **Note scenes where all attempts tie in q.** They cannot separate the arms but stay in the average.
   `\LunchTies` … `\RadioTies` count the scenes whose 3 primary attempts have the same true q (fact sheet A).
4. Optional: a sentence on cost per episode (hours of simulation), as context for why K and the scene counts are
   small.

## Pitfalls
- Do not report results here; only define them.
- Define the detector experiment here: τ = 0.01 primary, the τ sweep and the two detector controls post hoc. Leave its outcomes to Results.
- Be explicit that the 6 tasks appear in the training demonstrations, while the scenes and policy attempts are new.

## Deliverable
`sections/03_experiments.tex` and a hand-back note.
