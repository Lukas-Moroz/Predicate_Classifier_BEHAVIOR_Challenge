# Per-episode relative calibration: RESULTS (2026-12-01, EXPLORATORY: one seed, 3-6 LOTO folds per predicate)

Protocol: PROTOCOL.md (written first). Code: calib.py (pool), rollout_check.py (rollouts), inspect_start.py (assumption
check). Run: `bash pyrun.sh calib.py && bash pyrun.sh rollout_check.py` (CPU, ~minutes). Outputs: results_{oracle,detector}.json,
results_tables.md (all methods, per fold), start_check.json, rollout_check.csv. No fits, no new features, no Slurm job; held-out
tasks never read (asserted). All thresholds below are NESTED (chosen on the other tasks), so "global" here (0.646 OPEN) is
lower than v3_joint's published pooled-threshold number (0.713), which picked its threshold with the test fold included.

## Verified (pool, LOTO, mean fold balanced accuracy, nested threshold)
| crops | predicate | global (a) | best single method | nested method selection | gain vs global | folds ahead | elapsed-time baseline |
|---|---|---|---|---|---|---|---|
| oracle | inside (6) | 0.683 | 0.727 b_start_K20 | 0.677 | -0.006 | 2/6 | 0.724 |
| oracle | open (5) | 0.646 | 0.702 b_start_K20 | **0.689** | +0.043 | 3/5 | 0.606 |
| oracle | toggled_on (3) | 0.545 | 0.739 b_start_K3 | **0.739** | +0.194 | 3/3 | 0.768 |
| detector | inside (6) | 0.675 | 0.713 b_start_K5 | 0.685 | +0.011 | 4/6 | 0.724 |
| detector | open (5) | 0.602 | 0.681 b_start_K3 | 0.673 | +0.071 | 2/5 | 0.606 |
| detector | toggled_on (3) | 0.477 | 0.682 d_runmin | 0.682 | +0.205 | 3/3 | 0.768 |
- Pre-registered "helps" rule (nested gain >= 0.02 and ahead in a majority of folds): oracle OPEN yes, oracle TOGGLED_ON yes,
  detector TOGGLED_ON yes; INSIDE no (both); detector OPEN no (gain +0.071 but only 2/5 folds ahead).
- Start-offset (b) is the method that wins; causal z-score / rank (c1, c2) are worse than global everywhere.
- OPEN task 2 (oracle 0.52 -> 0.76 with b_start_K20; detector 0.51 -> 0.68) is the task D found broken by threshold transfer:
  the start offset removes most of that per-task shift. Task 8 is not rescued (~0.5 in every method).
- Assumption check (start_check.json): first-K sampled truth is all-false in 100% of OPEN and TOGGLED_ON pool sequences,
  94% of INSIDE (K<=10). Pool sequences start near the episode start for OPEN/TOGGLED (median t_norm 0.02 / 0.006), INSIDE later (0.12).
- TOGGLED_ON remains below the elapsed-time baseline even calibrated (0.739 vs 0.768); OPEN calibrated is well above it.

## Verified (rollouts, frozen full-pool oracle choice, scored frames only; 11,325 of 32,100 rows have a logit)
| predicate / task | method, thr | FPR thr_v2 global -> calibrated | positive frames called positive |
|---|---|---|---|
| toggled_on / radio | b_start_K3, 7.10 | 0.632 -> 0.034 | 4/5 -> 0/5 (calibrated pos scores 2.5-7.0; AUROC 0.565 -> 0.664) |
| inside / trash | b_start_K20, 4.18 | 0.032 -> 0.682 | no positives |
| open / fridge | b_start_K20, 4.43 | 0.159 -> 0.677 | no positives |
| inside / fridge (tupperware) | b_start_K20, 4.18 | 0.000 -> 0.012 | no positives |

## Interpretation (not verified)
- On demo-pool data, per-episode relative calibration fixes much of the cross-task offset (OPEN, TOGGLED_ON), consistent
  with the D finding that ranking survives while one global threshold does not.
- It does NOT transfer to rollouts as frozen: rollout episodes start with the object far/small in view (fridge open first-20
  median logit -13.4), so "relative to start" inflates every later frame (trash/fridge FPR ~0.68). Radio false alarms collapse
  but so do the 5 true positives. The start-state anchor depends on how the episode begins; demo starts and policy starts differ.
- Practical reading: calibration is a real lever, but the anchor must be visibility-aware (e.g. anchor on the first frames where
  the object is reasonably large in view) before it can be used on rollouts; that would be a new pre-registered variant.

## Limits
3-6 folds, one seed, one config; method grid small and fixed in advance; rollout check has 5 radio positives and no inside/open
positives; detector OOF only exists for the selected config.
