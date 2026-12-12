# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all_tau0.3_base_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.222 | [0.067, 0.411] | -0.033 | [-0.128, +0.050] | 0.45 | -0.05 |
| q_endonly_prereg | 0.233 | [0.083, 0.417] | -0.022 | [-0.122, +0.061] | 0.52 | -0.09 |
| q_amended_lastvis | 0.389 | [0.194, 0.600] | +0.133 | [+0.039, +0.250] | 0.73 | 0.51 |
| q_endonly_lastvis | 0.383 | [0.183, 0.600] | +0.128 | [+0.033, +0.244] | 0.70 | 0.46 |
| q_amended_proposed | 0.389 | [0.189, 0.589] | +0.133 | [+0.044, +0.250] | 0.73 | 0.48 |
| q_endonly_proposed | 0.383 | [0.183, 0.600] | +0.128 | [+0.033, +0.244] | 0.70 | 0.43 |
| q_amended_prereg__detvis | 0.217 | [0.061, 0.406] | -0.039 | [-0.133, +0.039] | 0.43 | -0.08 |
| q_endonly_prereg__detvis | 0.233 | [0.083, 0.417] | -0.022 | [-0.122, +0.061] | 0.52 | -0.12 |
| q_amended_lastvis__detvis | 0.350 | [0.178, 0.528] | +0.094 | [+0.000, +0.211] | 0.65 | 0.65 |
| q_endonly_lastvis__detvis | 0.350 | [0.183, 0.528] | +0.094 | [+0.000, +0.211] | 0.65 | 0.66 |
| q_amended_proposed__detvis | 0.350 | [0.183, 0.522] | +0.094 | [+0.017, +0.211] | 0.65 | 0.65 |
| q_endonly_proposed__detvis | 0.350 | [0.178, 0.522] | +0.094 | [+0.000, +0.211] | 0.65 | 0.66 |
| q_amended_prereg__detgeom | 0.222 | [0.056, 0.422] | -0.033 | [-0.139, +0.061] | 0.50 | -0.11 |
| q_endonly_prereg__detgeom | 0.233 | [0.067, 0.428] | -0.022 | [-0.128, +0.078] | 0.57 | -0.09 |
| q_amended_lastvis__detgeom | 0.331 | [0.125, 0.556] | +0.075 | [-0.022, +0.203] | 0.62 | 0.34 |
| q_endonly_lastvis__detgeom | 0.331 | [0.133, 0.553] | +0.075 | [-0.022, +0.200] | 0.62 | 0.29 |
| q_amended_proposed__detgeom | 0.331 | [0.131, 0.550] | +0.075 | [-0.022, +0.200] | 0.62 | 0.32 |
| q_endonly_proposed__detgeom | 0.331 | [0.128, 0.556] | +0.075 | [-0.025, +0.203] | 0.62 | 0.26 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_lastvis | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_proposed | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_proposed | 0.167 | [0.089, 0.250] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_endonly_lastvis__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_amended_proposed__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_endonly_proposed__detvis | 0.161 | [0.089, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_amended_prereg__detgeom | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg__detgeom | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_lastvis__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_proposed__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_proposed__detgeom | 0.167 | [0.089, 0.250] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.269 | [0.208, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis | 0.389 | [0.294, 0.479] | +0.119 | [+0.068, +0.175] | 0.82 | 0.64 |
| q_endonly_lastvis | 0.383 | [0.286, 0.475] | +0.114 | [+0.058, +0.175] | 0.80 | 0.61 |
| q_amended_proposed | 0.389 | [0.294, 0.478] | +0.119 | [+0.068, +0.174] | 0.82 | 0.64 |
| q_endonly_proposed | 0.383 | [0.285, 0.475] | +0.114 | [+0.058, +0.174] | 0.80 | 0.61 |
| q_amended_prereg__detvis | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detvis | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detvis | 0.385 | [0.293, 0.472] | +0.115 | [+0.064, +0.172] | 0.79 | 0.67 |
| q_endonly_lastvis__detvis | 0.379 | [0.282, 0.467] | +0.110 | [+0.056, +0.169] | 0.78 | 0.65 |
| q_amended_proposed__detvis | 0.385 | [0.294, 0.471] | +0.115 | [+0.064, +0.172] | 0.79 | 0.67 |
| q_endonly_proposed__detvis | 0.379 | [0.283, 0.471] | +0.110 | [+0.056, +0.168] | 0.78 | 0.65 |
| q_amended_prereg__detgeom | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detgeom | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detgeom | 0.353 | [0.258, 0.447] | +0.083 | [+0.031, +0.147] | 0.70 | 0.55 |
| q_endonly_lastvis__detgeom | 0.358 | [0.261, 0.453] | +0.089 | [+0.028, +0.153] | 0.72 | 0.53 |
| q_amended_proposed__detgeom | 0.353 | [0.258, 0.444] | +0.083 | [+0.028, +0.144] | 0.70 | 0.55 |
| q_endonly_proposed__detgeom | 0.358 | [0.264, 0.450] | +0.089 | [+0.028, +0.156] | 0.72 | 0.53 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.450]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__detgeom | 0.300 | [0.167, 0.434] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

