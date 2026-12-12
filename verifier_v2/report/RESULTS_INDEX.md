# Results index: claim -> number -> source (from RESUME.md, 2026-12-02)

All numbers are leave-one-task-out (LOTO) over non-held-out tasks unless marked. "strict" = threshold chosen on the other folds; "pooled" = one
threshold over all OOF logits (test task included, optimistic). Rollout numbers are exploratory. Held-out tasks: not evaluated yet (HELDOUT_READINESS.md).
Paths relative to verifier_v2/.

| # | claim | number | where | Thu | report | figure |
|---|---|---|---|---|---|---|
| 1 | Frozen SigLIP base verifier tells open from closed on unseen tasks (all frames) | bacc 0.879 strict (0.881 pooled), AUROC 0.939, elapsed 0.567; ahead 23/24 tasks; strict-verified | model/experiments/open_v2_loto/selection.md; strict_threshold/open_v2/results_open_v2.json | yes | yes | figs/a |
| 2 | Only failure task: T8 (upper cabinet) | 0.503 vs elapsed 0.662 | same | yes | yes | figs/a |
| 3 | Near the opening moment (open_hard) it is not verified | v3_joint open 0.713 pooled -> 0.634 strict, AUROC 0.820, 2/5 folds | strict_threshold/RESULTS.md, v3_joint/RESULTS.md | yes | yes | figs/b |
| 4 | inside / toggled_on not verified | v3_joint inside 0.687/AUROC 0.672; toggled 0.661 pooled -> 0.545 strict, AUROC 0.807; both below elapsed | strict_threshold/results.json | yes | yes | figs/b |
| 5 | Ranking good, threshold does not transfer (calibration) | so400m open AUROC 0.886 but strict bacc 0.679; task 2 0.839 -> 0.537 | strict_threshold/RESULTS.md | yes | yes | figs/b, figs/c |
| 6 | Pooled thresholds are optimistic; report strict | under strict thresholds no open_hard/inside/toggled model is verified | strict_threshold/RESULTS.md | brief | yes | - |
| 7 | Larger encoder (size only, everything else fixed) improves ranking | median dAUROC open +0.054 (48/50 configs), toggled +0.097 (43/50), inside +0.044 (35/50); strict bacc open +0.048, toggled +0.061, inside -0.001 | report/size_ablation.md | one line | yes | - |
| 8 | M2-selected model = so400m GC_mlp64 (pooled + zero-shot scalars) | macro bacc 0.727 / AUROC 0.839 (pooled) | spatial_loto/final_m2/m2_selection.json, compare/compare.md | no | yes | - |
| 9 | Spatial patch grids do not help over pooled | base S4 open 0.711 vs v3 0.713 (pooled), strict 0.638 | spatial_loto/compare/compare.md | no | yes | - |
| 10 | Fine-tuning top 4 vision blocks helps (open_v2 subset, 4 mixed-task folds) | 0.905 strict vs frozen 0.869 (+0.035, CI [0.022,0.051], 22/24 tasks); AUROC 0.966 vs 0.933 | finetune/results/main_v2/RESULTS.md; strict_threshold/finetune_v2 | one line | yes | figs/b |
| 11 | Grounding: detector crops cost accuracy for open/toggled | AUROC open 0.82 -> 0.70, toggled 0.81 -> 0.72, inside 0.67 -> 0.73 (noise); open wrong-instance rows AUROC 0.30 | grounding/loto_detector/RESULTS.md | yes | yes | figs/d |
| 12 | Per-episode calibration helps demos, fails on rollouts | toggled 0.545 -> 0.739, open 0.646 -> 0.689 (strict LOTO); rollouts trash FPR 2.4% -> 26%, fridge 16% -> 68% | model/experiments/calibration/RESULTS.md | no | yes | - |
| 13 | Real pi0.5 rollouts: trash inside ranks above chance but threshold too conservative | AUROC 0.704, FPR 2.4%, TPR 11% (11,066 pos frames, 9 eps) | rollout_eval/SCORES_V3_oracle_v2.md | yes | yes | figs/e |
| 14 | Radio toggled_on at chance on rollouts | AUROC 0.51, FPR 66% (7 pos frames) | same | yes | yes | - |
| 15 | so400m on rollouts: small ranking gain, thresholds still fail | trash AUROC 0.704 -> 0.724; radio 0.51 -> 0.67 but FPR 92%; fridge FPR 16% -> 2.6% | rollout_eval/spatial_so400m/SCORES_SO400M_oracle_v2.md | no | yes | - |
| 16 | Latch (memory) false completions | 54/134 atom-episodes (v3_joint, oracle_v2) | rollout_eval/SCORES_V3_oracle_v2.md | yes | yes | figs/e |
| 17 | Failure mode: referent (crop holds another open door) | fridge joints ~0 (max 0.013 rad), head fires on an oven/cabinet door | RESUME.md LATCH MISFIRE; figs/failures/latch_fridge301.jpg | yes | yes | failures |
| 18 | Failure mode: held can at the bin rim looks "inside" | truth 0 verified on sheets | figs/failures/latch_trash309_can3.jpg | yes | yes | failures |
| 19 | Failure mode: simulator ontop flickers while plate is carried | chicken-on-plate tiles labelled 0 | data_relational/ontop_v2/DATA_REPORT.md; figs/failures/ontop_chicken_plate_tiles.png | maybe | yes | failures |
| 20 | Visibility as an extra question: no help to tracking | D-B -0.012 (1/6 folds); inside +0.027 headline (5/6) | model/experiments/questions/selection.md, compare_A1_A0.md | no | yes | - |
| 21 | Held-at-rim question does not reduce rim false alarms | rim FPR 0.551 -> 0.587 | questions/compare_A3_A0.md | no | yes | - |
| 22 | ontop/touching/nextto barely learnable (2 folds, weak) | ontop 0.570, touching 0.554, nextto 0.649; joint head hurts toggled task 70 (-0.206) | model/experiments/ontop_loto/R/selection.md, J/ | no | yes | - |
| 23 | Labels: simulator truth, -1 only if unknown; flags separate | open_v2 2,446 and inside_v2 23,240 rows restored to truth | train_sets/*_truth/manifest.json | method | yes | - |

Not yet available: held-out (M2) numbers; detector-crop scoring of the new rollouts and the redo rollouts (queued).
