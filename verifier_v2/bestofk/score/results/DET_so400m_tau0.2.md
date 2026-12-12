# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all_tau0.2_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.175 | [0.044, 0.328] | -0.081 | [-0.172, +0.006] | 0.38 | -0.25 |
| q_endonly_prereg | 0.186 | [0.042, 0.367] | -0.069 | [-0.167, +0.025] | 0.38 | -0.16 |
| q_amended_lastvis | 0.381 | [0.175, 0.592] | +0.125 | [+0.019, +0.247] | 0.73 | 0.47 |
| q_endonly_lastvis | 0.408 | [0.208, 0.617] | +0.153 | [+0.053, +0.267] | 0.80 | 0.46 |
| q_amended_proposed | 0.347 | [0.133, 0.567] | +0.092 | [-0.047, +0.239] | 0.68 | 0.41 |
| q_endonly_proposed | 0.342 | [0.125, 0.567] | +0.086 | [-0.053, +0.231] | 0.65 | 0.38 |
| q_amended_prereg__detvis | 0.211 | [0.094, 0.344] | -0.044 | [-0.133, +0.044] | 0.43 | -0.13 |
| q_endonly_prereg__detvis | 0.183 | [0.075, 0.308] | -0.072 | [-0.167, +0.025] | 0.40 | -0.24 |
| q_amended_lastvis__detvis | 0.350 | [0.178, 0.528] | +0.094 | [+0.000, +0.211] | 0.65 | 0.64 |
| q_endonly_lastvis__detvis | 0.350 | [0.183, 0.528] | +0.094 | [+0.000, +0.211] | 0.65 | 0.66 |
| q_amended_proposed__detvis | 0.350 | [0.183, 0.522] | +0.094 | [+0.017, +0.211] | 0.65 | 0.64 |
| q_endonly_proposed__detvis | 0.350 | [0.178, 0.522] | +0.094 | [+0.000, +0.211] | 0.65 | 0.66 |
| q_amended_prereg__detgeom | 0.164 | [0.039, 0.306] | -0.092 | [-0.164, -0.025] | 0.35 | -0.41 |
| q_endonly_prereg__detgeom | 0.158 | [0.050, 0.292] | -0.097 | [-0.169, -0.031] | 0.35 | -0.37 |
| q_amended_lastvis__detgeom | 0.339 | [0.122, 0.567] | +0.083 | [-0.044, +0.228] | 0.63 | 0.41 |
| q_endonly_lastvis__detgeom | 0.342 | [0.133, 0.567] | +0.086 | [-0.044, +0.231] | 0.65 | 0.33 |
| q_amended_proposed__detgeom | 0.322 | [0.106, 0.550] | +0.067 | [-0.067, +0.211] | 0.63 | 0.36 |
| q_endonly_proposed__detgeom | 0.325 | [0.108, 0.558] | +0.069 | [-0.069, +0.219] | 0.65 | 0.26 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.09 |
| q_endonly_prereg | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.09 |
| q_amended_lastvis | 0.161 | [0.083, 0.250] | +0.000 | [-0.067, +0.061] | 0.71 | -0.02 |
| q_endonly_lastvis | 0.161 | [0.083, 0.250] | +0.000 | [-0.067, +0.061] | 0.71 | -0.02 |
| q_amended_proposed | 0.161 | [0.083, 0.250] | +0.000 | [-0.067, +0.061] | 0.71 | -0.02 |
| q_endonly_proposed | 0.161 | [0.083, 0.244] | +0.000 | [-0.067, +0.061] | 0.71 | -0.02 |
| q_amended_prereg__detvis | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.13 |
| q_endonly_prereg__detvis | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.13 |
| q_amended_lastvis__detvis | 0.142 | [0.064, 0.228] | -0.019 | [-0.083, +0.042] | 0.67 | -0.05 |
| q_endonly_lastvis__detvis | 0.142 | [0.064, 0.231] | -0.019 | [-0.083, +0.042] | 0.67 | -0.05 |
| q_amended_proposed__detvis | 0.142 | [0.067, 0.228] | -0.019 | [-0.086, +0.042] | 0.67 | -0.05 |
| q_endonly_proposed__detvis | 0.142 | [0.064, 0.231] | -0.019 | [-0.086, +0.042] | 0.67 | -0.05 |
| q_amended_prereg__detgeom | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.09 |
| q_endonly_prereg__detgeom | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.09 |
| q_amended_lastvis__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.050] | 0.68 | -0.10 |
| q_endonly_lastvis__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.044] | 0.68 | -0.10 |
| q_amended_proposed__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.044] | 0.68 | -0.10 |
| q_endonly_proposed__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.050] | 0.68 | -0.10 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.281 | [0.214, 0.344] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_endonly_prereg | 0.281 | [0.214, 0.347] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_amended_lastvis | 0.400 | [0.310, 0.483] | +0.131 | [+0.079, +0.185] | 0.85 | 0.74 |
| q_endonly_lastvis | 0.401 | [0.314, 0.485] | +0.132 | [+0.083, +0.186] | 0.88 | 0.74 |
| q_amended_proposed | 0.400 | [0.311, 0.483] | +0.131 | [+0.082, +0.183] | 0.85 | 0.74 |
| q_endonly_proposed | 0.401 | [0.312, 0.483] | +0.132 | [+0.083, +0.185] | 0.88 | 0.74 |
| q_amended_prereg__detvis | 0.281 | [0.214, 0.344] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_endonly_prereg__detvis | 0.281 | [0.214, 0.347] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_amended_lastvis__detvis | 0.367 | [0.279, 0.451] | +0.097 | [+0.033, +0.164] | 0.73 | 0.57 |
| q_endonly_lastvis__detvis | 0.372 | [0.282, 0.456] | +0.103 | [+0.040, +0.165] | 0.78 | 0.58 |
| q_amended_proposed__detvis | 0.367 | [0.282, 0.450] | +0.097 | [+0.035, +0.164] | 0.73 | 0.57 |
| q_endonly_proposed__detvis | 0.372 | [0.287, 0.458] | +0.103 | [+0.040, +0.165] | 0.78 | 0.58 |
| q_amended_prereg__detgeom | 0.275 | [0.208, 0.342] | +0.006 | [+0.000, +0.017] | 0.53 | 0.14 |
| q_endonly_prereg__detgeom | 0.275 | [0.208, 0.342] | +0.006 | [+0.000, +0.017] | 0.53 | 0.14 |
| q_amended_lastvis__detgeom | 0.350 | [0.253, 0.444] | +0.081 | [+0.031, +0.139] | 0.70 | 0.47 |
| q_endonly_lastvis__detgeom | 0.361 | [0.267, 0.458] | +0.092 | [+0.036, +0.150] | 0.76 | 0.49 |
| q_amended_proposed__detgeom | 0.350 | [0.256, 0.447] | +0.081 | [+0.031, +0.142] | 0.70 | 0.47 |
| q_endonly_proposed__detgeom | 0.361 | [0.267, 0.453] | +0.092 | [+0.036, +0.153] | 0.76 | 0.49 |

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

