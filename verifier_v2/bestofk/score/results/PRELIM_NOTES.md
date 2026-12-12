# Preliminary best-of-K read (2026-12-07 ~13:00 UTC). EXPLORATORY: not final.
Scope: table batch1_20261207 (191 finished episodes at 11:00 UTC); base classifier (classifier_plus_base) only;
lunch 19 of 20 scenes (303 att2 finished later), toys 0 complete scenes, so400m not yet scored.
Files: PRELIM_batch1_base.md (classifier), PRELIM_batch1_controls.md (classifier-free controls).

Verified numbers (q_amended_*, K = 3, 95% bootstrap CI over scenes):
| task | Random | Perfect | Classifier, pre-registered frames | Classifier, proposed frames | vis-only control, proposed | geometry control, proposed |
|---|---|---|---|---|---|---|
| lunch (19) | 0.272 | 0.430 | 0.313 (+0.041 [+0.015, +0.073]) | 0.376 (+0.104 [+0.045, +0.167]) | 0.310 (+0.038 [-0.015, +0.099]) | 0.425 (+0.154 [+0.110, +0.202]) |
| trash (20) | 0.161 | 0.333 | 0.283 (+0.122 [+0.039, +0.211]) | 0.303 (+0.142 [+0.061, +0.228]) | 0.192 (+0.031 [+0.000, +0.078]) | 0.319 (+0.158 [+0.078, +0.247]) |
| radio (20) | 0.300 | 0.550 | 0.300 (+0.000) | 0.300 (+0.000) | n/a | n/a |

Reading (interpretation, not yet checked further):
- The classifier beats the visibility-only control (lunch +0.104 vs +0.038), so it reads something from the image
  beyond "is the atom in view".
- A classifier-free heuristic on the same oracle crops (item 2D box >= 50% inside the container 2D box, simulator
  poses) does better than the classifier (lunch 0.425, close to Perfect 0.430). Under oracle localization, pose
  geometry alone nearly solves attempt selection for inside; the classifier's value has to be argued for the setting
  without simulator poses (detector crops), which this experiment does not test.
- Radio: toggled_on threshold logit is 9.83 (pooled OOF bacc 0.576), so the classifier calls the radio off on every
  frame; estimates all tie and Classifier = Random by construction.

## 2026-12-07 18:20 UTC: so400m (PRIMARY encoder) on the same table (PRELIM_batch1_so400m.md)
| task | Random | Perfect | so400m, pre-registered frames | so400m, proposed frames | base, proposed frames |
|---|---|---|---|---|---|
| lunch (19) | 0.272 | 0.430 | 0.316 (+0.044 [+0.018, +0.076]) | 0.363 (+0.091 [+0.026, +0.161]) | 0.376 (+0.104) |
| trash (20) | 0.161 | 0.333 | 0.317 (+0.156 [+0.078, +0.239]) | 0.333 (+0.172 [+0.094, +0.256]) = Perfect | 0.303 (+0.142) |
| radio (20) | 0.300 | 0.550 | 0.300 | 0.300 | 0.300 |
End-of-episode atom-call accuracy vs simulator truth (proposed frames): lunch 0.811, trash 0.928, toys 0.875 (8 eps).
Radio diagnosis (rows.parquet, visible radio frames): base calls "on" 0 of 860 frames, so400m 2 of 860. On FINAL
frames the mean logit barely differs between radio on and off (so400m -0.79 vs -0.87; base -2.92 vs -4.29), so a
different threshold would not rescue radio: the classifier does not see whether this radio is on.
