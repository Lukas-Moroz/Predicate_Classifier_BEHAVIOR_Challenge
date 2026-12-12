# Audit C: ontop LOTO + auxiliary questions (read-only, 2026-12-01)
Paths are relative to `verifier_v2/`. Nothing was edited, rerun or submitted. Re-scoring of the existing OOF logits was done in the encoder SIF with scratch scripts (read-only bind):
`/tmp/claude-0/-mnt-lustre-koa-scratch-lmoroz-BEHAVIOR-1K-lukas-testing-predicate-classifier/c2341c33-afc3-494b-965b-4c5f926d8285/scratchpad/ontop_q/{loto_thr.py,q_thr.py}` (outputs `*_out.txt` in the same folder). Both scripts reproduce the published pooled-threshold numbers exactly before adding the stricter reading.
"Other-task thr" means the threshold is chosen on the other folds only, so the test task is never used (the RESUME CALIBRATION rule). The published numbers use one pooled-OOF threshold that includes the test task, while the elapsed-time baseline already uses other-task thresholds (`v3_joint/loto_v3.py:485-486`). That makes the published comparison lean toward the model.

## 1. ontop_loto (extract 15706440 -> LOTO 15706441)
### VERIFIED: job status
- Extract finished: `model/runs/slurm-verifier-v2-open-15706440.log:83-85` (117,032 rows, 58.1 img/s, `DONE MODE=extract` 08:14:42). The sha256 `cd1586d1…` matches `model/features/c52c3500f3df8d92/DONE.json`.
- LOTO finished both arms with no OOM. It ran with workers=4 (`logs/slurm-ontop-loto-15706441.log:1`). Arm R: 20 configs x 2 folds (log:7, 47), selected at log:48. Arm J: 11 fits (log:117, 139), selected at log:140. Done at 08:32:27 (log:208). The fits were fast (J took about 1 min per fold, not the 25 min estimated), so the WORKERS=2 advice was not needed.
- Held-out: R `heldout_tasks=[85]` (log:2), folds [67, 70] (log:4). J `heldout_tasks=[11,85,89]` (log:112), and its 11 folds exclude 11/82/83/86/85/89 (log:114). `loto_ontop.py:14-15` refuses `final`/`tracker`. No held-out evaluation took place.

### VERIFIED: arm R (primary, selected `A_linear_wd0.01_ep5`; `R/selection.md:12-14`, log:60-68, slices log:91-111)
| predicate | fold 67 (clean truth) model / elapsed | fold 70 (UNSTABLE truth) model / elapsed | published verdict |
|---|---|---|---|
| ontop | 0.608 (other-task thr 0.603) / 0.577 | 0.532 (other-task thr **0.500**) / 0.423 | gap +0.070, 2/2 -> "YES" |
| touching | 0.579 (0.560) / 0.559 | 0.530 (0.500) / 0.423 | gap +0.063, 2/2 -> "YES" |
| nextto | 0.521 (0.521) / 0.563 | 0.778 (0.722) / 0.560 | 1/2 -> no |
- Stable-truth slice (no flicker or offset_ambiguous): ontop fold 67 0.619 pooled / 0.613 other-task thr (n=5,263), AUROC 0.733. Fold 70: 0.567 pooled / **0.500** other-task thr (n=5,757).
- With other-task thresholds: ontop mean is 0.551 vs elapsed 0.500 (gap +0.051, right at the bar). Touching mean is 0.530 vs 0.491 (gap +0.039, **fails**).
- In fold 70 the model reaches exactly 0.500 with other-task thresholds, meaning it predicts a single class. It is "ahead" there only because elapsed time scores below chance (0.423, AUROC 0.41).
- Under the per-fold reading in the brief ("beats elapsed by >= 0.05 in each fold"), ontop fails at both thresholds: fold 67 is only +0.031 (pooled) or +0.026 (other-task). The code implements a different rule: mean gap >= 0.05 and simply ahead in each fold.

### VERIFIED: arm J (ontop as a 4th predicate in the v3 joint head, `A_mlp256_do0.5_wd0.01_ep20`; log:152-166, `J/slices.md`)
- ontop, touching and nextto collapse to chance. ontop: fold 67 0.495 (AUROC **0.370**, below chance), fold 70 0.497. With other-task thresholds, fold 67 drops to 0.406.
- Interference vs v3_joint, pooled thresholds (`J/slices.md` interference table, log:205-207):
  - open 0.713 -> 0.703 (folds 25 -0.040, 67 -0.032)
  - inside 0.687 -> 0.703 (fold 62 +0.126)
  - **toggled_on 0.661 -> 0.584 (fold 70 -0.206)**
- With other-task thresholds: J gives open 0.628, toggled_on 0.502, inside 0.697. The v3 figures with nested thresholds from `calibration/RESULTS.md:12-14` are 0.646, 0.545 and 0.683. I quote those three; I did not recompute them.

### INTERPRETATION
- ontop: "passes rule on 2 folds (weak)" holds only for the clean-truth fold under the mean-gap reading. It fails the stricter per-fold +0.05 reading. DESIGN.md's smoke run showed random features also pass this 2-fold rule, so this is **not evidence of visual verification**. touching does not survive other-task thresholds.
- Adding ontop to the shared head hurts. It does not learn ontop, and toggled_on on task 70 falls sharply. Keep ontop out of the joint head.

## 2. questions (A0 / A1 / A3)
### VERIFIED: job status
- **No Slurm logs exist** in `questions/logs/`, even though `loto_cpu.sbatch:16` sends output there. The evidence is `logs/commands.log` plus the runtime JSONs:
  - The first run crashed with `BrokenProcessPool` (`logs/run_main_20261201T065152.log`, tail).
  - The A0+A1 run started at 08:02 on cn-08-01-00 (commands.log:8), followed by select/compare/tracker at 08:33 (lines 9-11).
  - The A0+A1+A3 run started at 10:50 on vn-08-05-01 (line 12), followed by select (11:05:58), compare A1-A0, tracker (11:06:43) and compare A3-A0 (lines 13-16).
- Completeness: `oof/` holds 324 files, which equals 3 arms x 4 configs x 27 folds. All arms report "4 configs complete" (`selection.md:4,29,56`). **A2 was not run.**
- Held-out: `rows.parquet` and the question rows contain only the 27 pool tasks with split in {train, val}. Tasks 11/82/83/86/85/89 and test_episode rows are absent (checked by q_thr.py).
- Tracker was rerun on the final OOF: commands.log:15 runs it at 11:06:43, and `tracker/*.{md,json,parquet}` have mtime 11:06. The directory mtime of 08:33 is misleading.
- `RESULTS.md` and `DEVIATIONS.md` are missing, although PROTOCOL.md:138-143 requires them. The PROTOCOL says "no job is submitted", but sbatch was used. That deviation is not recorded.

### VERIFIED: headline (original question; selected config is `A_mlp256_do0.5_wd0.01_ep20` in every arm)
| predicate | A0 pooled / other-task thr | A1 | A3 | elapsed | rule (other-task thr) |
|---|---|---|---|---|---|
| open (24 folds) | 0.875 / 0.873 | 0.877 / 0.876 | 0.876 / 0.875 | 0.572 | **passes in all arms: 23/24 folds ahead by >= 0.05** |
| inside (6) | 0.708 / 0.702 | 0.735 / 0.731 | 0.700 / 0.679 | 0.717 | fails (A1: 3/6 ahead) |
| toggled_on (3) | 0.733 / 0.705 | 0.738 / 0.728 | 0.698 / 0.666 | 0.768 | fails (0-1/3) |

- A1 - A0 (`compare_A1_A0.md:7-24`): macro +0.012. Inside +0.027, A1 ahead in 5/6 folds (4/6 with other-task thresholds: 62 +0.075, 70 +0.062, 91 +0.054). Inside A1 also gains in all 4 configs (+0.016 to +0.069).
- A3 - A0 (`compare_A3_A0.md:7-24`): macro **-0.014**, toggled_on -0.035.

### VERIFIED: per-question results
- Q1 visibility:
  - open: 0.828 / AUROC 0.919 over 23 folds, but the base rate is 0.892.
  - inside: **0.542 / 0.593**, close to chance (`selection.md:53-54`; per fold `tracker/tracker.md:16`).
- Q6 held-at-rim (A3): 0.720 / AUROC 0.859 over 5 scored folds, base rate 0.014 (`selection.md:80`).
- Near-rim inside false-alarm rate (pre-registered rule: lower in >= 3 rim folds and no macro drop > 0.02):
  - A0 0.551 -> A3 0.587, lower in 2/5 folds -> **fails**.
  - A1 0.551 -> **0.788**, lower in 1/5 folds. Recall rose 0.660 -> 0.771, so A1's inside gain partly comes from calling more frames "inside".
- Q2 degree, Q3 occluder, Q4 object-in-crop and Q5 paraphrases were built into the question data, but only A2 would train them, so they are **unscored**. Contact/touching was excluded by PROTOCOL.md:83-84 (these three sets have no label for it).

### VERIFIED: tracker, Approach D vs baseline B (`tracker/tracker.md:7-18`)
- Nested-LOTO results:
  - D 0.739
  - B on A1 logits 0.751
  - D - B = -0.012, D ahead in 1/6 folds -> "no evidence that the visibility question helps", per the pre-registered rule.
- B on A1 logits vs B on A0 logits: +0.056 (0.751 vs 0.695), ahead in 4/6 folds. This comparison is not pre-registered.
- The oracle-visibility latch scores 0.742, below B on A1 logits.

### INTERPRETATION
- Training with the visibility question improves the inside Q0 logits (AUROC 0.740 -> 0.833, tracker +0.056). Using Q1 as a skip gate (Approach D) does not help, because inside Q1 is barely learned.
- The headline gain is below the 0.05 scale of the rule. It does not make inside visually verified, and it comes with a higher near-rim false-alarm rate.
- Q6 is learnable but does not reduce rim false alarms.
- OPEN passes the rule robustly on open_v2_truth (24 folds), even though v3_joint on open_hard did not (3/5). This is new and should be cross-checked against `open_v2_loto`.

## 3. Next actions (exact)
1. Report ontop as "R: clean-truth fold 0.603 vs elapsed 0.577 at other-task threshold; fold 70 at chance; not verified (fails per-fold +0.05; 2-fold rule passed by random features)". Do not add ontop to the joint head (J result).
2. Settle in PROTOCOL_V3 which reading of "visually verified" applies: mean gap with simply-ahead folds (as coded), or +0.05 in each fold (as worded in the brief). Also make the model's threshold other-task like the baseline's.
3. questions: write `RESULTS.md` and `DEVIATIONS.md` (sbatch use; missing Slurm logs, which could be recovered with `sacct -j 15706069,15706486 -o JobID,State,ExitCode,MaxRSS` from a login node).
4. Optional pre-registered follow-up: run A2 for Q2-Q5. Pre-register "B on A1 logits vs B on A0 logits" before claiming the +0.056 tracker gain.
5. Cross-check questions A0 OPEN (0.873, 23/24) against the open_v2 LOTO selection (audit A) before quoting it as a headline.
