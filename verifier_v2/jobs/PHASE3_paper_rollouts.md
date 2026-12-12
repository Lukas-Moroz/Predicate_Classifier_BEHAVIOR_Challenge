# Phase 3 paper rollout scoring
- **What** — Build the frozen sel9–sel12 cohort, extract both crop variants, and score the same joint head and rule-v2 thresholds used for v3.
- **Why** — Add 39 previously unscored run/episode records. These repeat task-instance IDs from v3. Keep their outputs separate and identify shared instances in any uncertainty analysis.
- **Estimate** — Approximately 4–7 GPU job-hours and 1–3 CPU job-hours. Measured throughput and queue wait determine actual runtime.
- **Dependencies** — Six allocations with guarded submission. The oracle-only result can finish if the detector path fails. The paired result also requires the detector and its features.

A stub scheduler verified all six submissions, the paired-score fan-in, the queue display, and duplicate protection. An actual CPU table-builder smoke on the first cohort episode produced 96 rows for 32 head frames. This checks cohort selection and the table path. Full cohort, CUDA extraction, detector scoring and queue admission remain unverified. Run from the predicate_classifier directory with `bash verifier_v2/jobs/PHASE3_paper_rollouts.sh`.
