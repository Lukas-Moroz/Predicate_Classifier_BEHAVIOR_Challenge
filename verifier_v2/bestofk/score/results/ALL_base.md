# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_base, /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch2_base)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.317 | [0.167, 0.472] | +0.061 | [-0.017, +0.150] | 0.63 | 0.35 |
| q_amended_prereg | 0.317 | [0.167, 0.472] | +0.061 | [-0.022, +0.150] | 0.63 | 0.35 |
| q_endonly_lastvis | 0.422 | [0.217, 0.633] | +0.167 | [+0.072, +0.278] | 0.83 | 0.74 |
| q_amended_lastvis | 0.433 | [0.233, 0.633] | +0.178 | [+0.089, +0.289] | 0.90 | 0.75 |
| q_endonly_proposed | 0.422 | [0.217, 0.633] | +0.167 | [+0.072, +0.278] | 0.83 | 0.74 |
| q_amended_proposed | 0.433 | [0.233, 0.633] | +0.178 | [+0.089, +0.289] | 0.90 | 0.75 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.233]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.283 | [0.150, 0.422] | +0.122 | [+0.039, +0.211] | 0.85 | 0.65 |
| q_amended_prereg | 0.283 | [0.150, 0.428] | +0.122 | [+0.039, +0.211] | 0.85 | 0.65 |
| q_endonly_lastvis | 0.300 | [0.161, 0.450] | +0.139 | [+0.056, +0.228] | 0.90 | 0.71 |
| q_amended_lastvis | 0.300 | [0.161, 0.444] | +0.139 | [+0.056, +0.233] | 0.90 | 0.71 |
| q_endonly_proposed | 0.303 | [0.167, 0.447] | +0.142 | [+0.058, +0.228] | 0.91 | 0.78 |
| q_amended_proposed | 0.303 | [0.164, 0.444] | +0.142 | [+0.061, +0.231] | 0.91 | 0.78 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.208, 0.333]; Perfect 0.425 [0.350, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg | 0.314 | [0.233, 0.397] | +0.044 | [+0.019, +0.075] | 0.67 | 0.45 |
| q_amended_prereg | 0.314 | [0.231, 0.400] | +0.044 | [+0.017, +0.075] | 0.67 | 0.45 |
| q_endonly_lastvis | 0.379 | [0.279, 0.475] | +0.110 | [+0.051, +0.169] | 0.78 | 0.75 |
| q_amended_lastvis | 0.374 | [0.272, 0.469] | +0.104 | [+0.050, +0.163] | 0.77 | 0.75 |
| q_endonly_proposed | 0.379 | [0.275, 0.475] | +0.110 | [+0.053, +0.169] | 0.78 | 0.75 |
| q_amended_proposed | 0.374 | [0.275, 0.469] | +0.104 | [+0.050, +0.163] | 0.77 | 0.75 |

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

