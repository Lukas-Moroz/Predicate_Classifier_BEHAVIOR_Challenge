# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_tau0.1_base_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.290 | [0.174, 0.410] | -0.001 | [-0.062, +0.051] | 0.53 | 0.09 |
| q_endonly_prereg | 0.303 | [0.176, 0.436] | +0.011 | [-0.046, +0.064] | 0.53 | 0.02 |
| q_amended_lastvis | 0.344 | [0.208, 0.481] | +0.053 | [-0.028, +0.136] | 0.58 | 0.23 |
| q_endonly_lastvis | 0.317 | [0.192, 0.450] | +0.025 | [-0.036, +0.083] | 0.52 | 0.06 |
| q_amended_proposed | 0.336 | [0.203, 0.475] | +0.044 | [-0.042, +0.131] | 0.57 | 0.20 |
| q_endonly_proposed | 0.308 | [0.183, 0.442] | +0.017 | [-0.047, +0.078] | 0.50 | -0.03 |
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
| q_amended_prereg | 0.161 | [0.078, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | -0.04 |
| q_endonly_prereg | 0.161 | [0.083, 0.250] | +0.000 | [-0.039, +0.044] | 0.65 | -0.04 |
| q_amended_lastvis | 0.186 | [0.106, 0.278] | +0.025 | [-0.019, +0.067] | 0.73 | 0.17 |
| q_endonly_lastvis | 0.186 | [0.106, 0.272] | +0.025 | [-0.019, +0.067] | 0.73 | 0.17 |
| q_amended_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.019, +0.064] | 0.73 | 0.15 |
| q_endonly_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.019, +0.067] | 0.73 | 0.15 |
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
| q_amended_prereg | 0.256 | [0.178, 0.336] | -0.014 | [-0.058, +0.025] | 0.43 | 0.21 |
| q_endonly_prereg | 0.260 | [0.182, 0.343] | -0.010 | [-0.057, +0.031] | 0.46 | 0.25 |
| q_amended_lastvis | 0.360 | [0.272, 0.442] | +0.090 | [+0.043, +0.144] | 0.68 | 0.74 |
| q_endonly_lastvis | 0.360 | [0.275, 0.442] | +0.090 | [+0.044, +0.143] | 0.68 | 0.73 |
| q_amended_proposed | 0.360 | [0.274, 0.440] | +0.090 | [+0.043, +0.144] | 0.68 | 0.73 |
| q_endonly_proposed | 0.360 | [0.275, 0.443] | +0.090 | [+0.044, +0.143] | 0.68 | 0.71 |
| q_amended_prereg__detvis | 0.267 | [0.181, 0.361] | -0.003 | [-0.064, +0.064] | 0.40 | 0.14 |
| q_endonly_prereg__detvis | 0.271 | [0.181, 0.361] | +0.001 | [-0.058, +0.067] | 0.42 | 0.17 |
| q_amended_lastvis__detvis | 0.319 | [0.236, 0.406] | +0.050 | [+0.003, +0.108] | 0.63 | 0.35 |
| q_endonly_lastvis__detvis | 0.319 | [0.228, 0.411] | +0.050 | [+0.000, +0.108] | 0.64 | 0.31 |
| q_amended_proposed__detvis | 0.317 | [0.231, 0.406] | +0.047 | [-0.000, +0.106] | 0.62 | 0.32 |
| q_endonly_proposed__detvis | 0.317 | [0.225, 0.411] | +0.047 | [-0.006, +0.108] | 0.62 | 0.27 |
| q_amended_prereg__detgeom | 0.281 | [0.194, 0.369] | +0.011 | [-0.044, +0.064] | 0.55 | 0.18 |
| q_endonly_prereg__detgeom | 0.285 | [0.200, 0.371] | +0.015 | [-0.039, +0.068] | 0.57 | 0.22 |
| q_amended_lastvis__detgeom | 0.361 | [0.267, 0.453] | +0.092 | [+0.036, +0.153] | 0.75 | 0.47 |
| q_endonly_lastvis__detgeom | 0.367 | [0.267, 0.458] | +0.097 | [+0.042, +0.158] | 0.78 | 0.47 |
| q_amended_proposed__detgeom | 0.357 | [0.261, 0.449] | +0.087 | [+0.033, +0.149] | 0.72 | 0.45 |
| q_endonly_proposed__detgeom | 0.362 | [0.263, 0.454] | +0.093 | [+0.036, +0.154] | 0.75 | 0.45 |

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

