# Next steps (2026-12-07 04:45 UTC)
- GPU queue (uh, fairshare 0): estimated start for inside_new feature extraction 2026-12-14. CPU fallback
  (job 15790658, ics691g) runs at 2.0 img/s -> ~32 h for base; so400m not feasible on CPU.
- When ece605 job 15788279 (lunch scenes 10-19 x att1-3) ends: submit `ece605_combo.sbatch` (features base+so400m
  on GPUs 0,1; 3 rollout pairs on the rest) with ITEMS = not-yet-done items among lunch att2/att3 scenes 0-9 and toys
  att1-3 scenes 0-9 (format TASK:RUN_TAG:INDEX); cancel the matching pending uh array elements first.
  - Then: scancel the CPU base job 15790658 and move its partial output aside (inside_new/base -> base_cpu_partial)
    BEFORE the combo job reaches extraction, so GPU features are not mixed with CPU chunks.
  - fit_plus refits (15788552 so400m waits on GPU job 15788551; 15790659 base waits on CPU job) must be re-pointed:
    cancel and resubmit fit_plus.sbatch <enc> after the combo job's features exist (inside_new/<enc>/features/*/features.pt).

## Update 2026-12-07 ~05:55 UTC
- so400m features are running on the uh GPU queue after all (15788551, gn-16-26-00, 9.8 img/s, ~4.7 h left);
  fit_plus so400m 15788552 follows automatically.
- base: CPU job cancelled (partial output moved to inside_new/base_cpu_partial_15790658, unused); GPU job 15793144,
  fit_plus base 15793145 after it.
- So when submitting ece605_combo.sbatch: set FEATURES to only the encoders whose features are NOT yet done or
  running (likely FEATURES=""), so all 8 GPUs can run 4 rollout pairs (then edit RG/NPAIRS logic: with FEATURES=""
  k=0 and all 8 GPUs go to rollouts automatically).
