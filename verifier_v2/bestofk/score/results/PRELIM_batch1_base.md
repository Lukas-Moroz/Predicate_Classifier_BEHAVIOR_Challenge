# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_base)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 0 scenes with 3 attempts; left out (fewer attempts): {301: 1, 302: 1, 303: 1, 304: 1, 305: 1, 306: 1, 307: 1, 308: 1}
## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.233]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.283 | [0.150, 0.433] | +0.122 | [+0.039, +0.211] | 0.85 | 0.65 |
| q_amended_prereg | 0.283 | [0.150, 0.428] | +0.122 | [+0.039, +0.211] | 0.85 | 0.65 |
| q_endonly_lastvis | 0.300 | [0.161, 0.450] | +0.139 | [+0.056, +0.228] | 0.90 | 0.71 |
| q_amended_lastvis | 0.300 | [0.167, 0.450] | +0.139 | [+0.056, +0.228] | 0.90 | 0.71 |
| q_endonly_proposed | 0.303 | [0.169, 0.444] | +0.142 | [+0.061, +0.233] | 0.91 | 0.78 |
| q_amended_proposed | 0.303 | [0.167, 0.444] | +0.142 | [+0.061, +0.228] | 0.91 | 0.78 |

## preparing_lunch_box: 19 scenes with 3 attempts; left out (fewer attempts): {303: 2}
- scenes where all attempts have equal true q: 2 of 19
- Random 0.272 [0.205, 0.339]; Perfect 0.430 [0.351, 0.509]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.313 | [0.228, 0.401] | +0.041 | [+0.015, +0.070] | 0.65 | 0.46 |
| q_amended_prereg | 0.313 | [0.228, 0.401] | +0.041 | [+0.015, +0.073] | 0.65 | 0.46 |
| q_endonly_lastvis | 0.382 | [0.276, 0.478] | +0.110 | [+0.050, +0.174] | 0.76 | 0.74 |
| q_amended_lastvis | 0.376 | [0.269, 0.474] | +0.104 | [+0.047, +0.165] | 0.75 | 0.74 |
| q_endonly_proposed | 0.382 | [0.276, 0.482] | +0.110 | [+0.050, +0.173] | 0.76 | 0.74 |
| q_amended_proposed | 0.376 | [0.272, 0.478] | +0.104 | [+0.045, +0.167] | 0.75 | 0.74 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.433]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

