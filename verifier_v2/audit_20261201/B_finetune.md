# Audit B: `model/experiments/finetune/` overnight jobs (2026-12-01, read-only; Claude)
Paths are relative to `model/experiments/finetune/`. Nothing in the experiment folder was written. The report was run in the verified SIF with `/mnt/lustre/koa/scratch/lmoroz` bound **read-only**, `FT_EXP` set to the experiment folder, and `--out` pointing to scratch:
`ft.py report --out <scratchpad>/finetune/results_main` (`cmd_report` only reads `plan/`, `runs/baseline`, `runs/main` and the features, and writes only `--out`; checked at ft.py:546-656).
Scratch outputs: `/tmp/claude-0/-mnt-lustre-koa-scratch-lmoroz-BEHAVIOR-1K-lukas-testing-predicate-classifier/c2341c33-afc3-494b-965b-4c5f926d8285/scratchpad/finetune/{results_main/RESULTS.md,results_main/results.json,scripts/}`

## VERIFIED: job status
| job | status | evidence |
|---|---|---|
| baseline 15706401_[0-3] | done, about 2 min per fold | `logs/slurm-ft-baseline-15706401_{0..3}.log:6` "done"; `runs/baseline/fold*/DONE.json` |
| cache 15706400 | done: 62,037 crops in 818 s; crop check max \|diff\| 1.19e-7 | `logs/slurm-ft-cache-15706400.log:67-69` |
| smoke 15706402 (lr3e-5, fold 0, 30 steps) | **PASSED** | `logs/slurm-ft-smoke-15706402.log:36-37`, `runs/smoke/15706402/smoke_passed.json` |
| train _0,_1,_2,_3 (lr1e-5, folds 0-3) | **done** | `_0.log:106`, `_1.log:105`, `_2.log:105`, `_3.log:111` ("DONE") |
| train _5,_7 (lr3e-5, folds 1 and 3) | **done** | `_5.log:105`, `_7.log:111` |
| train _4,_6 (lr3e-5, folds 0 and 2) | **FAILED in the in-job quick smoke and never trained** | `_4.log:22-23`, `_6.log:22-23`: `AssertionError: 4/6 steps had non-finite gradients` / `SMOKE FAILED` (exit 5) |

- Smoke: Quadro RTX 5000 with 15.6 GiB (`smoke.log:2`). Step-0 cosine against the cached embeddings was 1.000000 in fp32 and 0.999977 under fp16 autocast (`:4-5`). Peak memory was 6.47 GiB allocated and 7.36 GiB reserved (well under the 14 GiB abort limit). Training ran at 83.8 img/s; eval ran at 125 img/s.
  4/30 steps had non-finite gradient norms (steps 1-4, `:7-10`). That is the GradScaler calibrating its loss scale down from 65536 and skipping those steps, and it is within the gate.
- 6 completed runs: 1 invocation each, `resumed_at_least_once: false`, about 2,000-2,045 s of training and about 37 min wall time each. Peak was 6.43 GiB allocated. No timeouts and no OOMs.
  No non-finite loss appears in the training logs or in `log.jsonl` (loss scale stayed at 8192-32768). All `logits_ep{0..3}.npy` are finite. No determinism warnings or errors in any log.
- **Cause of _4 and _6 (from the code):** `cmd_smoke` (ft.py:310-345) steps at the **full LR with no warm-up**. The real `cmd_train` uses a 100-step warm-up (ft.py:466-468).
  The in-job gate runs `--steps 6` (train_gpu.sbatch) against a threshold of `n_nonfinite <= steps//2 = 3`. The same config and fold 0 had already passed the 30-step gating smoke with 4/30. The failure is therefore a gate artefact, not a training divergence.
  The smoke is deterministic: `_4.log` steps 0-5 have the same losses and gradient norms as the 15706402 smoke. **A plain resubmit of ids 4 and 6 will fail the same way.**
- **Held-out tasks untouched:** `plan/PLAN.json` heldout = [11, 82, 83, 86]. The plan subset contains 24 tasks and none is held out.
  Every `runs/main/*/fold*/test_rows.npy` and every baseline test row maps only to the fold's 6 pool tasks; baseline rows are `pool & usable & tfold==k`, ft.py:80-82. The 24 evaluated task ids in the report contain none of 11/82/83/86.

## VERIFIED: results (`ft.py report`, unedited code; 3 of 6 candidates, because `last4_lr3e-5` is incomplete and the report lists it as missing)
Metric: mean per-task balanced accuracy over 24 tasks, using a single pooled-OOF threshold (DESIGN primary). Fold values are means over each fold's 6 tasks.
| model | mean task BA | fold0 | fold1 | fold2 | fold3 | mean task AUROC | thr (logit) |
|---|---|---|---|---|---|---|---|
| ft `last4_lr1e-5_ep1` (**selected**) | **0.9088** | 0.930 | 0.827 | 0.925 | 0.953 | 0.9664 | -5.02 |
| ft `last4_lr1e-5_ep3` | 0.9106 | 0.931 | 0.834 | 0.920 | 0.958 | 0.9687 | -8.66 |
| ft `last4_lr1e-5_ep2` | 0.8978 | 0.930 | 0.762 | 0.931 | 0.968 | 0.9640 | -5.78 |
| b2 frozen winner, all training rows | 0.8708 | 0.897 | 0.764 | 0.893 | 0.929 | 0.9334 | -1.65 |
| b1 frozen, matched subset rows | 0.8530 | 0.881 | 0.726 | 0.884 | 0.921 | 0.9235 | -0.67 |
| ft ep0 (untouched, fp16) | 0.8528 | 0.880 | 0.726 | 0.885 | 0.920 | 0.9235 | -0.67 |
| elapsed time (normalised) | 0.5645 | 0.567 | 0.609 | 0.575 | 0.507 | 0.5746 | — |

Selection follows the pre-registered tie rule: ep3 − ep1 = 0.0018 BA and 0.0023 AUROC, both inside 0.005, so the candidate with fewer epochs (ep1) wins.
- **Rule 1 (beats frozen b2): PASS, provisional.** Gap +0.0380 (≥ 0.02); ahead in 4/4 folds (≥ 3); task-bootstrap 95% CI [+0.025, +0.052] excludes 0; ahead in 22/24 tasks.
  Matched-data gap against b1: +0.0558, CI [+0.037, +0.077], 4/4 folds.
- **Rule 2 (visually verified against elapsed time):** PASS for all three models. Selected model: +0.344, 23/24 tasks, 4/4 folds. b2: +0.306, 23/24, 4/4. b1: +0.289, 22/24, 4/4.
- **Rule 3 (fp16 precision control):** PASS. ep0 scores 0.8528 against b1's 0.8530 (|Δ| 0.0002 ≤ 0.01).
- Per-task gaps (selected − b2): the largest gain is task 67 (+0.154). Task 40 got worse (−0.031) and task 72 is flat (−0.002).
  Fold 1 is still weak: task 8 has BA 0.51 (about chance) and task 2 has BA 0.69.

## INTERPRETATION / caveats
1. **The verdict is provisional because the pre-registered candidate set is incomplete (3 of 6).** The `last4_lr3e-5` candidates could change which model is selected.
   Its fold-1 and fold-3 logits exist but were deliberately not scored, to avoid post-hoc selection. Every lr1e-5 epoch beats b2 by ≥ 0.027, so the qualitative answer is unlikely to flip. It is still not the pre-registered result until all 6 exist.
2. **Threshold optimism.** The pooled-OOF threshold includes the test fold (see RESUME "CALIBRATION 2026-12-01"). I ran a sensitivity check that is NOT pre-registered (`scripts/sens.py`), choosing the threshold on the other 3 folds. It gives b2 0.8691, ft ep1 0.9045 and ft ep3 0.8958.
   ep1 − b2 = +0.035, CI [+0.022, +0.051], 22/24 tasks. ep3 − b2 = +0.027, CI [+0.008, +0.047], only 17/24 tasks. The benefit survives this check, with a smaller margin for ep3.
3. Fine-tuning shifts the logit scale a lot (selected threshold −5.0 vs b2 −1.65). This fits the team's "calibration, not ranking" synthesis. Before any rollout or detector-crop use, re-check calibration transfer; this experiment does not test it.
4. Single seed and non-monotonic epochs: fold 1 goes 0.827 → 0.762 → 0.834 across ep1/2/3. The CI covers task sampling only, not seed or epoch noise.
5. Scope (DESIGN): oracle crops, stride-4 subset rows, new task in seen scenes, 18 training tasks per fold. These numbers are not comparable to the `open_v2_loto` numbers except through b2.

## Exact next actions (owner decides; nothing was submitted or edited)
1. Complete `last4_lr3e-5` folds 0 and 2. This needs an approved, documented deviation, because resubmitting the existing `train_gpu.sbatch` fails deterministically. Options:
   (a) a copy of the sbatch whose in-job smoke uses `--steps 30` (the same as the gating smoke that passed this config and fold). The ft.py code SHA and `definition.json` stay unchanged because the sbatch is not hashed. Submit it as `sbatch --array=4,6 <copy>`.
   (b) the same copy with the quick smoke skipped for ids 4 and 6 only. Record the deviation in DESIGN/SUBMIT before submitting.
2. Then, from the experiment folder: `bash pyrun.sh ft.py report --out results/main`. The official report is not written yet; my scratch copy is not the record. Compare its selection with the provisional ep1.
3. Report the other-fold-threshold numbers next to the primary numbers (caveat 2), labelled as a sensitivity analysis.
4. Any refit on 24 tasks or held-out (11/82/83/86) evaluation stays the owner's decision (DESIGN "Not decided"), and only after step 2.
