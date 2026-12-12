# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_tau0.1_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.303 | [0.174, 0.439] | +0.011 | [-0.057, +0.081] | 0.53 | 0.18 |
| q_endonly_prereg | 0.300 | [0.175, 0.431] | +0.008 | [-0.056, +0.067] | 0.53 | 0.16 |
| q_amended_lastvis | 0.357 | [0.208, 0.507] | +0.065 | [-0.021, +0.154] | 0.59 | 0.43 |
| q_endonly_lastvis | 0.346 | [0.208, 0.488] | +0.054 | [-0.026, +0.135] | 0.57 | 0.32 |
| q_amended_proposed | 0.399 | [0.249, 0.549] | +0.107 | [+0.017, +0.203] | 0.64 | 0.47 |
| q_endonly_proposed | 0.371 | [0.229, 0.513] | +0.079 | [-0.006, +0.168] | 0.57 | 0.37 |
| q_amended_prereg__detvis | 0.312 | [0.208, 0.417] | +0.021 | [-0.039, +0.081] | 0.54 | 0.26 |
| q_endonly_prereg__detvis | 0.296 | [0.185, 0.406] | +0.004 | [-0.063, +0.071] | 0.51 | 0.11 |
| q_amended_lastvis__detvis | 0.312 | [0.207, 0.415] | +0.021 | [+0.000, +0.053] | 0.56 | 0.38 |
| q_endonly_lastvis__detvis | 0.312 | [0.207, 0.415] | +0.021 | [+0.000, +0.053] | 0.56 | 0.38 |
| q_amended_proposed__detvis | 0.312 | [0.207, 0.415] | +0.021 | [+0.000, +0.053] | 0.56 | 0.38 |
| q_endonly_proposed__detvis | 0.312 | [0.208, 0.418] | +0.021 | [+0.000, +0.053] | 0.56 | 0.38 |
| q_amended_prereg__detgeom | 0.335 | [0.206, 0.469] | +0.043 | [-0.003, +0.100] | 0.56 | 0.08 |
| q_endonly_prereg__detgeom | 0.328 | [0.194, 0.467] | +0.036 | [-0.025, +0.101] | 0.57 | 0.06 |
| q_amended_lastvis__detgeom | 0.390 | [0.240, 0.542] | +0.099 | [+0.014, +0.193] | 0.59 | 0.49 |
| q_endonly_lastvis__detgeom | 0.394 | [0.244, 0.546] | +0.103 | [+0.018, +0.197] | 0.62 | 0.46 |
| q_amended_proposed__detgeom | 0.382 | [0.235, 0.532] | +0.090 | [+0.001, +0.188] | 0.59 | 0.48 |
| q_endonly_proposed__detgeom | 0.386 | [0.233, 0.538] | +0.094 | [+0.006, +0.193] | 0.62 | 0.44 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.161 | [0.078, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.00 |
| q_endonly_prereg | 0.161 | [0.083, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.00 |
| q_amended_lastvis | 0.186 | [0.106, 0.278] | +0.025 | [-0.019, +0.067] | 0.73 | 0.19 |
| q_endonly_lastvis | 0.186 | [0.106, 0.272] | +0.025 | [-0.019, +0.067] | 0.73 | 0.19 |
| q_amended_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.019, +0.064] | 0.73 | 0.17 |
| q_endonly_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.019, +0.067] | 0.73 | 0.17 |
| q_amended_prereg__detvis | 0.144 | [0.067, 0.233] | -0.017 | [-0.061, +0.033] | 0.62 | -0.05 |
| q_endonly_prereg__detvis | 0.144 | [0.067, 0.228] | -0.017 | [-0.061, +0.033] | 0.62 | -0.05 |
| q_amended_lastvis__detvis | 0.164 | [0.097, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_endonly_lastvis__detvis | 0.164 | [0.094, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_amended_proposed__detvis | 0.164 | [0.097, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_endonly_proposed__detvis | 0.164 | [0.097, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_amended_prereg__detgeom | 0.161 | [0.083, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.04 |
| q_endonly_prereg__detgeom | 0.161 | [0.078, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.04 |
| q_amended_lastvis__detgeom | 0.175 | [0.094, 0.267] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |
| q_endonly_lastvis__detgeom | 0.175 | [0.092, 0.267] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |
| q_amended_proposed__detgeom | 0.175 | [0.094, 0.267] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |
| q_endonly_proposed__detgeom | 0.175 | [0.092, 0.267] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.267 | [0.192, 0.344] | -0.003 | [-0.032, +0.028] | 0.43 | 0.23 |
| q_endonly_prereg | 0.282 | [0.199, 0.367] | +0.013 | [-0.026, +0.057] | 0.47 | 0.22 |
| q_amended_lastvis | 0.372 | [0.289, 0.453] | +0.103 | [+0.042, +0.161] | 0.76 | 0.74 |
| q_endonly_lastvis | 0.385 | [0.300, 0.467] | +0.115 | [+0.061, +0.175] | 0.78 | 0.72 |
| q_amended_proposed | 0.372 | [0.289, 0.456] | +0.103 | [+0.044, +0.164] | 0.76 | 0.74 |
| q_endonly_proposed | 0.376 | [0.293, 0.458] | +0.107 | [+0.054, +0.163] | 0.76 | 0.71 |
| q_amended_prereg__detvis | 0.283 | [0.199, 0.372] | +0.014 | [-0.032, +0.072] | 0.43 | 0.15 |
| q_endonly_prereg__detvis | 0.296 | [0.208, 0.385] | +0.026 | [-0.022, +0.083] | 0.48 | 0.16 |
| q_amended_lastvis__detvis | 0.326 | [0.246, 0.408] | +0.057 | [+0.011, +0.113] | 0.63 | 0.40 |
| q_endonly_lastvis__detvis | 0.337 | [0.242, 0.426] | +0.068 | [+0.013, +0.129] | 0.67 | 0.34 |
| q_amended_proposed__detvis | 0.326 | [0.244, 0.410] | +0.057 | [+0.011, +0.111] | 0.63 | 0.40 |
| q_endonly_proposed__detvis | 0.329 | [0.235, 0.419] | +0.060 | [+0.010, +0.118] | 0.64 | 0.32 |
| q_amended_prereg__detgeom | 0.297 | [0.217, 0.382] | +0.028 | [-0.010, +0.071] | 0.58 | 0.23 |
| q_endonly_prereg__detgeom | 0.296 | [0.212, 0.381] | +0.026 | [-0.011, +0.069] | 0.57 | 0.18 |
| q_amended_lastvis__detgeom | 0.361 | [0.265, 0.456] | +0.092 | [+0.033, +0.154] | 0.75 | 0.52 |
| q_endonly_lastvis__detgeom | 0.364 | [0.262, 0.458] | +0.094 | [+0.038, +0.157] | 0.75 | 0.52 |
| q_amended_proposed__detgeom | 0.361 | [0.265, 0.454] | +0.092 | [+0.036, +0.153] | 0.75 | 0.52 |
| q_endonly_proposed__detgeom | 0.364 | [0.264, 0.458] | +0.094 | [+0.037, +0.156] | 0.75 | 0.52 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.433]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis | 0.300 | [0.167, 0.434] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

