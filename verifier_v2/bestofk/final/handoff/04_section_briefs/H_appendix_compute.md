# Brief H: Appendix, compute and reproducibility (optional)

## Goal
A short appendix in the spirit of the Whisper-ATC sample's compute section: what hardware and cluster was used, what
each stage costs, and how the numbers can be regenerated.

## Read first
1. `../01_PROJECT_RECAP.md` sections 6–7.
2. `03_paper_skeleton/sections/07_appendix.tex`. The classifier table and data-handling notes are done; compute is a
   TODO.

## Facts you can use
- **Cluster.** University of Hawaiʻi KOA, Slurm.
  - Accounts: `uh` (shared CPU / GPU / sandbox partitions) and `ece605` (a node with 10× RTX A4000; one job at a time).
- **Simulator.** OmniGibson / Isaac Sim needs `quadro` or `ada` GPUs. Some nodes failed to render, and their episodes
  were re-run.
- **Episodes.** One OmniGibson run with π0.5 served alongside; long tasks take hours (toys about 2.4 h/episode).
- **Scoring.** SigLIP feature extraction on GPU, then CPU scoring and bootstrap.
- **Pipeline.** `final/run_final.sh` with STAGE = oracle | det | analysis.
  - Code is copied into `final/code/` with SHA256 sums.
  - `final_report.py` writes every table, figure and `numbers.tex`.
  - `results/CHECKS.md` holds the self-checks: evaluator scores match, options are reconstructed, reserved tasks are
    excluded, 3 attempts per scene, classifier OOF accuracy reproduces.

## Explore further (needs KOA access)
1. From `verifier_v2/bestofk/SUBMISSIONS.log` and `sacct`, tally:
   - the number of rollout episodes and GPU-hours per task;
   - feature-extraction GPU-hours;
   - CPU-hours for scoring.
   Use `sacct -X -o JobID,JobName,Partition,AllocTRES,Elapsed,State` over the job IDs in the log.
2. A small table: stage | hardware | jobs | wall-clock or GPU-hours.
3. One paragraph on reproducibility: which inputs are frozen, how to regenerate, and what the checks verify.

## Pitfalls
- Report only measured hours, not estimates. Write "≈" where an estimate cannot be avoided.
- Do not include account passwords, hostnames beyond "KOA", or user paths beyond the project folder.
- Do not mention `ics691g`; it was not used for this project.

## Deliverable
The compute subsection of `sections/07_appendix.tex`, plus the tally script or commands used.
