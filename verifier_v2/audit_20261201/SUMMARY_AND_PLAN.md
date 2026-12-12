# Overnight audit 2026-12-01 (~19:40 UTC): summary and plan

Read-only audit. No existing file was changed, no job submitted. Per-workstream reports:
`A_open_v2_spatial.md`, `B_finetune.md`, `C_ontop_questions.md`, `D_rollouts.md`; asset-overlap check in `E_asset_overlap/`.
Re-scoring scripts are copied next to the reports (`A_scripts/`, `B_scratch/`, `C_scratch/`, `D_scratch/`).
"Threshold excl. test" = decision threshold chosen on the other tasks only (stricter than the published pooled-OOF threshold).

## Job outcomes
| workstream | status | headline |
|---|---|---|
| open_v2 LOTO (OPEN-only, 24 folds) | FAILED: OOM x2, 0/24 folds; 15698970 never ran | no result |
| spatial LOTO base / so400m (5 OPEN folds) | done 550/550 fits each; `compare.py:79` TypeError, so no compare output | so400m OPEN 0.745 published, 0.68 thr excl. test, 3/5 folds: fails |
| questions A0/A1/A3 (27 folds) | done; A2 never ran; no RESULTS.md | **OPEN 0.873 vs elapsed 0.572, 23/24 folds ahead by >=0.05 (thr excl. test)** |
| finetune (4-fold task CV, open_v2) | 6/8 runs; ids 4,6 failed the in-job 6-step smoke (lr 3e-5) | +0.038 over frozen b2 (0.909 vs 0.871), 4/4 folds; provisional |
| ontop LOTO (2 folds) | done | not verified (fold 67 +0.026; fold 70 = 0.500); arm J hurts toggled task 70 |
| rollouts + oracle_v2 scoring | oracle stages done; detector timed out at chunk 166/224 | trash inside AUROC 0.70 (11k pos frames) but TPR 0.11; radio 7 pos only |

## The main finding (VERIFIED from OOF files)
- The 24-task OPEN dataset makes OPEN pass the "visually verified" rule. Source: questions arm A0
  (`model/experiments/questions/selection_A0.json`), recomputed with thresholds chosen excluding the test task in
  `C_scratch/q_thr_out.txt`. This is a secondary run, not the pre-registered open_v2 LOTO, which never ran.
- On the 5 tasks shared with v3_joint, the mean goes 0.713 to 0.770. More training tasks help; the 19 new tasks are mostly easier.
  Task 8 is still at chance (0.505).
- **Scope caveat (VERIFIED, `E_asset_overlap/per_task.csv`):**
  - The pool has only 3 scenes, and 100% of each test task's target object models also occur in other pool tasks.
  - So LOTO measures "new task, known houses and cabinets", not new objects.
- **Held-out tasks** (metadata only, `heldout_overlap.log`):
  - 82, 83 and 86 are in an unseen scene (Rs_int), and only 2–12% of their rows show a known object model.
  - Task 11 is in a known scene, with 56% of rows showing a known model.
  - => The one-time held-out evaluation is the only real test of new-object/new-scene generalization.

## Other verified points
- Every "verified" claim must use thresholds chosen excluding the test task. Pooled-OOF thresholds inflated v3/spatial/ontop.
- INSIDE and TOGGLED_ON stay below elapsed time in every arm. Calibration (first-K reference) does not transfer to rollouts.
- Data issue: rollout trash sel2 instances 302/305 mix two jobs' outputs; exclude them from counts.

## Plan to Thursday 2026-12-03 (presentation)
1. **(User decision)** Run the ONE held-out evaluation (M2) for OPEN with the A0 config
   (`A_mlp256_do0.5_wd0.01_ep20`, frozen SigLIP-base, truth sets), threshold fixed from pool OOF.
   - CPU, about 1 h.
   - Report BA and AUROC per task, task 11 (known scene) separately from 82/83/86 (new scene), against elapsed time and zero-shot.
   - Needs the `final_m2` tooling pointed at the questions/A0 candidate.
2. Write `questions/RESULTS.md` and `DEVIATIONS.md`, and fix `spatial_loto/compare.py:79` and rerun it (seconds).
3. Fill the slides:
   - Slide 7 table = A0 LOTO plus held-out.
   - Add the scope caveat (3 scenes) and the threshold-transfer lesson.
   - INSIDE, TOGGLED and ontop are negative results; rollouts are a demo of the failure modes.

## For the papers (~Dec 10), optional GPU/CPU jobs the user submits
- open_v2 LOTO (pre-registered OPEN-only):
  - Mostly redundant with A0. Run it only as confirmation.
  - Command: `sbatch --cpus-per-task=9 --mem=120G --time=1-00:00:00 --export=ALL,WORKERS=3 loto_cpu.sbatch` (about 15 h).
- Finetune ids 4 and 6: need a documented deviation (in-job smoke `--steps 30`), then `ft.py report --out results/main`.
- Rollout detector resume (54 chunks, about 2 h GPU), then detector extract and score. Copy `SCORES_V3_oracle_v2.md` aside first.
- Detector-crop LOTO on the 24-task OPEN set: does the OPEN pass survive non-oracle crops?

## Stop
- More rollouts.
- ontop in the joint head.
- A2 questions, until pre-registered.
- Any latch or threshold tuning on rollouts.
