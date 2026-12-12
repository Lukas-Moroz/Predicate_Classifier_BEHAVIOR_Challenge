# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all_tau0.1_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.239 | [0.083, 0.417] | -0.017 | [-0.100, +0.056] | 0.47 | 0.14 |
| q_endonly_prereg | 0.283 | [0.111, 0.472] | +0.028 | [-0.072, +0.111] | 0.57 | 0.17 |
| q_amended_lastvis | 0.339 | [0.133, 0.558] | +0.083 | [-0.053, +0.225] | 0.63 | 0.40 |
| q_endonly_lastvis | 0.367 | [0.167, 0.575] | +0.111 | [-0.025, +0.244] | 0.70 | 0.27 |
| q_amended_proposed | 0.339 | [0.131, 0.556] | +0.083 | [-0.053, +0.228] | 0.63 | 0.35 |
| q_endonly_proposed | 0.333 | [0.125, 0.558] | +0.078 | [-0.061, +0.222] | 0.60 | 0.22 |
| q_amended_prereg__detvis | 0.289 | [0.156, 0.433] | +0.033 | [-0.056, +0.128] | 0.57 | 0.14 |
| q_endonly_prereg__detvis | 0.247 | [0.111, 0.392] | -0.008 | [-0.119, +0.108] | 0.48 | -0.04 |
| q_amended_lastvis__detvis | 0.278 | [0.150, 0.417] | +0.022 | [+0.000, +0.067] | 0.57 | 0.36 |
| q_endonly_lastvis__detvis | 0.278 | [0.150, 0.411] | +0.022 | [+0.000, +0.067] | 0.57 | 0.36 |
| q_amended_proposed__detvis | 0.278 | [0.150, 0.417] | +0.022 | [+0.000, +0.067] | 0.57 | 0.36 |
| q_endonly_proposed__detvis | 0.278 | [0.150, 0.417] | +0.022 | [+0.000, +0.067] | 0.57 | 0.36 |
| q_amended_prereg__detgeom | 0.242 | [0.100, 0.397] | -0.014 | [-0.042, +0.011] | 0.38 | -0.22 |
| q_endonly_prereg__detgeom | 0.214 | [0.067, 0.383] | -0.042 | [-0.108, +0.019] | 0.38 | -0.31 |
| q_amended_lastvis__detgeom | 0.322 | [0.117, 0.539] | +0.067 | [-0.056, +0.211] | 0.53 | 0.26 |
| q_endonly_lastvis__detgeom | 0.331 | [0.125, 0.550] | +0.075 | [-0.050, +0.217] | 0.58 | 0.22 |
| q_amended_proposed__detgeom | 0.306 | [0.106, 0.517] | +0.050 | [-0.078, +0.194] | 0.53 | 0.25 |
| q_endonly_proposed__detgeom | 0.314 | [0.103, 0.542] | +0.058 | [-0.078, +0.208] | 0.58 | 0.16 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.161 | [0.078, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.00 |
| q_endonly_prereg | 0.161 | [0.078, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.00 |
| q_amended_lastvis | 0.186 | [0.108, 0.275] | +0.025 | [-0.019, +0.067] | 0.73 | 0.19 |
| q_endonly_lastvis | 0.186 | [0.106, 0.275] | +0.025 | [-0.019, +0.067] | 0.73 | 0.19 |
| q_amended_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.019, +0.067] | 0.73 | 0.17 |
| q_endonly_proposed | 0.186 | [0.106, 0.272] | +0.025 | [-0.019, +0.064] | 0.73 | 0.17 |
| q_amended_prereg__detvis | 0.144 | [0.067, 0.233] | -0.017 | [-0.061, +0.033] | 0.62 | -0.05 |
| q_endonly_prereg__detvis | 0.144 | [0.067, 0.233] | -0.017 | [-0.061, +0.033] | 0.62 | -0.05 |
| q_amended_lastvis__detvis | 0.164 | [0.097, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_endonly_lastvis__detvis | 0.164 | [0.097, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_amended_proposed__detvis | 0.164 | [0.097, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_endonly_proposed__detvis | 0.164 | [0.100, 0.233] | +0.003 | [+0.000, +0.008] | 0.68 | 0.16 |
| q_amended_prereg__detgeom | 0.161 | [0.083, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.04 |
| q_endonly_prereg__detgeom | 0.161 | [0.083, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | 0.04 |
| q_amended_lastvis__detgeom | 0.175 | [0.094, 0.264] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |
| q_endonly_lastvis__detgeom | 0.175 | [0.094, 0.267] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |
| q_amended_proposed__detgeom | 0.175 | [0.094, 0.267] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |
| q_endonly_proposed__detgeom | 0.175 | [0.094, 0.264] | +0.014 | [-0.036, +0.061] | 0.72 | 0.13 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.267 | [0.192, 0.344] | -0.003 | [-0.031, +0.028] | 0.43 | 0.23 |
| q_endonly_prereg | 0.282 | [0.200, 0.365] | +0.013 | [-0.025, +0.056] | 0.47 | 0.22 |
| q_amended_lastvis | 0.372 | [0.289, 0.453] | +0.103 | [+0.044, +0.164] | 0.76 | 0.74 |
| q_endonly_lastvis | 0.385 | [0.301, 0.467] | +0.115 | [+0.060, +0.175] | 0.78 | 0.72 |
| q_amended_proposed | 0.372 | [0.289, 0.453] | +0.103 | [+0.044, +0.164] | 0.76 | 0.74 |
| q_endonly_proposed | 0.376 | [0.293, 0.458] | +0.107 | [+0.054, +0.164] | 0.76 | 0.71 |
| q_amended_prereg__detvis | 0.283 | [0.197, 0.374] | +0.014 | [-0.032, +0.074] | 0.43 | 0.15 |
| q_endonly_prereg__detvis | 0.296 | [0.208, 0.385] | +0.026 | [-0.022, +0.085] | 0.48 | 0.16 |
| q_amended_lastvis__detvis | 0.326 | [0.246, 0.407] | +0.057 | [+0.012, +0.112] | 0.63 | 0.40 |
| q_endonly_lastvis__detvis | 0.337 | [0.242, 0.426] | +0.068 | [+0.014, +0.129] | 0.67 | 0.34 |
| q_amended_proposed__detvis | 0.326 | [0.246, 0.408] | +0.057 | [+0.011, +0.111] | 0.63 | 0.40 |
| q_endonly_proposed__detvis | 0.329 | [0.237, 0.421] | +0.060 | [+0.008, +0.117] | 0.64 | 0.32 |
| q_amended_prereg__detgeom | 0.297 | [0.215, 0.381] | +0.028 | [-0.010, +0.071] | 0.58 | 0.23 |
| q_endonly_prereg__detgeom | 0.296 | [0.211, 0.382] | +0.026 | [-0.010, +0.069] | 0.57 | 0.18 |
| q_amended_lastvis__detgeom | 0.361 | [0.265, 0.454] | +0.092 | [+0.036, +0.154] | 0.75 | 0.52 |
| q_endonly_lastvis__detgeom | 0.364 | [0.264, 0.460] | +0.094 | [+0.036, +0.156] | 0.75 | 0.52 |
| q_amended_proposed__detgeom | 0.361 | [0.267, 0.454] | +0.092 | [+0.033, +0.153] | 0.75 | 0.52 |
| q_endonly_proposed__detgeom | 0.364 | [0.264, 0.458] | +0.094 | [+0.036, +0.156] | 0.75 | 0.52 |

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

