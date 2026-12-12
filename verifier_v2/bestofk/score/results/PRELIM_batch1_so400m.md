# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_so400m)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 0 scenes with 3 attempts; left out (fewer attempts): {301: 1, 302: 1, 303: 1, 304: 1, 305: 1, 306: 1, 307: 1, 308: 1}
## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.233]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.317 | [0.183, 0.450] | +0.156 | [+0.078, +0.239] | 0.95 | 0.72 |
| q_amended_prereg | 0.317 | [0.183, 0.450] | +0.156 | [+0.078, +0.239] | 0.95 | 0.72 |
| q_endonly_lastvis | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.76 |
| q_amended_lastvis | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.76 |
| q_endonly_proposed | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.80 |
| q_amended_proposed | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.80 |

## preparing_lunch_box: 19 scenes with 3 attempts; left out (fewer attempts): {303: 2}
- scenes where all attempts have equal true q: 2 of 19
- Random 0.272 [0.205, 0.339]; Perfect 0.430 [0.351, 0.509]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.316 | [0.231, 0.404] | +0.044 | [+0.018, +0.073] | 0.67 | 0.46 |
| q_amended_prereg | 0.316 | [0.231, 0.401] | +0.044 | [+0.018, +0.076] | 0.67 | 0.46 |
| q_endonly_lastvis | 0.365 | [0.257, 0.471] | +0.094 | [+0.032, +0.161] | 0.73 | 0.70 |
| q_amended_lastvis | 0.363 | [0.254, 0.465] | +0.091 | [+0.029, +0.158] | 0.73 | 0.70 |
| q_endonly_proposed | 0.365 | [0.257, 0.474] | +0.094 | [+0.032, +0.161] | 0.73 | 0.70 |
| q_amended_proposed | 0.363 | [0.254, 0.468] | +0.091 | [+0.026, +0.161] | 0.73 | 0.70 |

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

