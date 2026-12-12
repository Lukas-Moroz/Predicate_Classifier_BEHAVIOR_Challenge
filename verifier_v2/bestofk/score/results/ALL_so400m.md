# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_so400m, /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch2_so400m)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.339 | [0.183, 0.500] | +0.083 | [+0.017, +0.161] | 0.67 | 0.34 |
| q_amended_prereg | 0.339 | [0.178, 0.500] | +0.083 | [+0.011, +0.161] | 0.67 | 0.34 |
| q_endonly_lastvis | 0.450 | [0.250, 0.650] | +0.194 | [+0.089, +0.306] | 0.90 | 0.73 |
| q_amended_lastvis | 0.450 | [0.233, 0.650] | +0.194 | [+0.094, +0.306] | 0.90 | 0.73 |
| q_endonly_proposed | 0.450 | [0.233, 0.650] | +0.194 | [+0.094, +0.306] | 0.90 | 0.73 |
| q_amended_proposed | 0.450 | [0.233, 0.650] | +0.194 | [+0.094, +0.306] | 0.90 | 0.73 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.233]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.317 | [0.183, 0.450] | +0.156 | [+0.078, +0.239] | 0.95 | 0.72 |
| q_amended_prereg | 0.317 | [0.183, 0.450] | +0.156 | [+0.078, +0.239] | 0.95 | 0.72 |
| q_endonly_lastvis | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.76 |
| q_amended_lastvis | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.76 |
| q_endonly_proposed | 0.333 | [0.200, 0.483] | +0.172 | [+0.094, +0.256] | 1.00 | 0.80 |
| q_amended_proposed | 0.333 | [0.200, 0.467] | +0.172 | [+0.094, +0.256] | 1.00 | 0.80 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.208, 0.333]; Perfect 0.425 [0.350, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.317 | [0.236, 0.400] | +0.047 | [+0.022, +0.078] | 0.68 | 0.45 |
| q_amended_prereg | 0.317 | [0.233, 0.403] | +0.047 | [+0.022, +0.075] | 0.68 | 0.45 |
| q_endonly_lastvis | 0.364 | [0.264, 0.461] | +0.094 | [+0.033, +0.158] | 0.74 | 0.70 |
| q_amended_lastvis | 0.361 | [0.256, 0.461] | +0.092 | [+0.033, +0.156] | 0.74 | 0.71 |
| q_endonly_proposed | 0.364 | [0.261, 0.464] | +0.094 | [+0.036, +0.158] | 0.74 | 0.70 |
| q_amended_proposed | 0.361 | [0.258, 0.461] | +0.092 | [+0.033, +0.156] | 0.74 | 0.71 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.450]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

