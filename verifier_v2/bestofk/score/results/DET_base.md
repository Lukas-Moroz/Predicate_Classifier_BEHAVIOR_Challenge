# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all_base_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.275 | [0.125, 0.433] | +0.019 | [-0.072, +0.108] | 0.57 | -0.14 |
| q_endonly_prereg | 0.275 | [0.100, 0.458] | +0.019 | [-0.078, +0.114] | 0.50 | -0.08 |
| q_amended_lastvis | 0.258 | [0.100, 0.425] | +0.003 | [-0.089, +0.092] | 0.47 | -0.31 |
| q_endonly_lastvis | 0.275 | [0.100, 0.467] | +0.019 | [-0.078, +0.114] | 0.50 | -0.15 |
| q_amended_proposed | 0.219 | [0.083, 0.369] | -0.036 | [-0.144, +0.072] | 0.38 | -0.38 |
| q_endonly_proposed | 0.269 | [0.094, 0.467] | +0.014 | [-0.083, +0.106] | 0.48 | -0.31 |
| q_amended_prereg__detvis | 0.186 | [0.089, 0.292] | -0.069 | [-0.150, +0.000] | 0.38 | -0.25 |
| q_endonly_prereg__detvis | 0.186 | [0.086, 0.289] | -0.069 | [-0.153, +0.000] | 0.38 | -0.23 |
| q_amended_lastvis__detvis | 0.256 | [0.128, 0.400] | +0.000 | [+0.000, +0.000] | 0.50 | nan |
| q_endonly_lastvis__detvis | 0.256 | [0.128, 0.400] | +0.000 | [+0.000, +0.000] | 0.50 | nan |
| q_amended_proposed__detvis | 0.256 | [0.128, 0.400] | +0.000 | [+0.000, +0.000] | 0.50 | nan |
| q_endonly_proposed__detvis | 0.256 | [0.122, 0.400] | +0.000 | [+0.000, +0.000] | 0.50 | nan |
| q_amended_prereg__detgeom | 0.158 | [0.042, 0.300] | -0.097 | [-0.183, -0.017] | 0.25 | -0.37 |
| q_endonly_prereg__detgeom | 0.158 | [0.042, 0.300] | -0.097 | [-0.186, -0.017] | 0.25 | -0.25 |
| q_amended_lastvis__detgeom | 0.192 | [0.042, 0.375] | -0.064 | [-0.142, +0.008] | 0.35 | -0.05 |
| q_endonly_lastvis__detgeom | 0.192 | [0.050, 0.367] | -0.064 | [-0.144, +0.011] | 0.35 | -0.04 |
| q_amended_proposed__detgeom | 0.192 | [0.050, 0.367] | -0.064 | [-0.144, +0.011] | 0.35 | -0.07 |
| q_endonly_proposed__detgeom | 0.192 | [0.042, 0.367] | -0.064 | [-0.144, +0.008] | 0.35 | -0.11 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.197 | [0.100, 0.303] | +0.036 | [-0.017, +0.097] | 0.71 | 0.07 |
| q_endonly_prereg | 0.197 | [0.100, 0.306] | +0.036 | [-0.017, +0.097] | 0.71 | 0.07 |
| q_amended_lastvis | 0.197 | [0.100, 0.303] | +0.036 | [-0.017, +0.094] | 0.71 | 0.04 |
| q_endonly_lastvis | 0.197 | [0.100, 0.303] | +0.036 | [-0.017, +0.097] | 0.71 | 0.04 |
| q_amended_proposed | 0.192 | [0.100, 0.297] | +0.031 | [-0.014, +0.075] | 0.72 | 0.03 |
| q_endonly_proposed | 0.192 | [0.097, 0.294] | +0.031 | [-0.017, +0.075] | 0.72 | 0.03 |
| q_amended_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | 0.09 |
| q_endonly_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | 0.09 |
| q_amended_lastvis__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_lastvis__detvis | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_proposed__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_proposed__detvis | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_prereg__detgeom | 0.181 | [0.094, 0.272] | +0.019 | [-0.031, +0.081] | 0.68 | 0.15 |
| q_endonly_prereg__detgeom | 0.181 | [0.094, 0.278] | +0.019 | [-0.031, +0.081] | 0.68 | 0.15 |
| q_amended_lastvis__detgeom | 0.181 | [0.094, 0.275] | +0.019 | [-0.031, +0.081] | 0.68 | 0.12 |
| q_endonly_lastvis__detgeom | 0.181 | [0.094, 0.272] | +0.019 | [-0.031, +0.078] | 0.68 | 0.12 |
| q_amended_proposed__detgeom | 0.181 | [0.094, 0.275] | +0.019 | [-0.022, +0.058] | 0.68 | 0.14 |
| q_endonly_proposed__detgeom | 0.181 | [0.094, 0.275] | +0.019 | [-0.022, +0.058] | 0.68 | 0.14 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.303 | [0.219, 0.389] | +0.033 | [-0.025, +0.097] | 0.55 | 0.40 |
| q_endonly_prereg | 0.294 | [0.208, 0.383] | +0.025 | [-0.036, +0.089] | 0.52 | 0.34 |
| q_amended_lastvis | 0.306 | [0.217, 0.394] | +0.036 | [-0.022, +0.100] | 0.55 | 0.45 |
| q_endonly_lastvis | 0.300 | [0.208, 0.392] | +0.031 | [-0.039, +0.103] | 0.55 | 0.34 |
| q_amended_proposed | 0.293 | [0.200, 0.387] | +0.024 | [-0.043, +0.092] | 0.52 | 0.44 |
| q_endonly_proposed | 0.296 | [0.200, 0.392] | +0.026 | [-0.046, +0.101] | 0.55 | 0.28 |
| q_amended_prereg__detvis | 0.261 | [0.185, 0.343] | -0.008 | [-0.062, +0.042] | 0.47 | 0.02 |
| q_endonly_prereg__detvis | 0.261 | [0.176, 0.353] | -0.008 | [-0.076, +0.064] | 0.44 | -0.00 |
| q_amended_lastvis__detvis | 0.244 | [0.178, 0.313] | -0.025 | [-0.058, +0.007] | 0.44 | 0.13 |
| q_endonly_lastvis__detvis | 0.243 | [0.175, 0.308] | -0.026 | [-0.060, +0.006] | 0.43 | -0.06 |
| q_amended_proposed__detvis | 0.250 | [0.175, 0.329] | -0.019 | [-0.057, +0.018] | 0.46 | 0.13 |
| q_endonly_proposed__detvis | 0.249 | [0.175, 0.326] | -0.021 | [-0.058, +0.017] | 0.45 | -0.04 |
| q_amended_prereg__detgeom | 0.281 | [0.194, 0.367] | +0.011 | [-0.053, +0.069] | 0.55 | 0.04 |
| q_endonly_prereg__detgeom | 0.274 | [0.188, 0.364] | +0.004 | [-0.058, +0.065] | 0.52 | 0.02 |
| q_amended_lastvis__detgeom | 0.256 | [0.164, 0.350] | -0.014 | [-0.081, +0.050] | 0.50 | -0.15 |
| q_endonly_lastvis__detgeom | 0.260 | [0.167, 0.357] | -0.010 | [-0.078, +0.056] | 0.53 | -0.17 |
| q_amended_proposed__detgeom | 0.251 | [0.160, 0.349] | -0.018 | [-0.082, +0.042] | 0.51 | -0.17 |
| q_endonly_proposed__detgeom | 0.256 | [0.160, 0.354] | -0.014 | [-0.079, +0.046] | 0.53 | -0.18 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.450]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_prereg | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_lastvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_lastvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_proposed | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_proposed | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_prereg__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_prereg__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_lastvis__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_lastvis__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_proposed__detvis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_proposed__detvis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_prereg__detgeom | 0.300 | [0.167, 0.434] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_prereg__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_lastvis__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_lastvis__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_amended_proposed__detgeom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |
| q_endonly_proposed__detgeom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | -0.09 |

