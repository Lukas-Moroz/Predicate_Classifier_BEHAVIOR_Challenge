# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_tau0.2_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.251 | [0.144, 0.365] | -0.040 | [-0.101, +0.015] | 0.46 | -0.07 |
| q_endonly_prereg | 0.243 | [0.125, 0.372] | -0.049 | [-0.119, +0.018] | 0.44 | -0.02 |
| q_amended_lastvis | 0.394 | [0.251, 0.533] | +0.103 | [+0.031, +0.186] | 0.64 | 0.44 |
| q_endonly_lastvis | 0.421 | [0.283, 0.558] | +0.129 | [+0.058, +0.210] | 0.70 | 0.47 |
| q_amended_proposed | 0.382 | [0.235, 0.533] | +0.090 | [+0.003, +0.181] | 0.64 | 0.48 |
| q_endonly_proposed | 0.392 | [0.246, 0.542] | +0.100 | [+0.011, +0.189] | 0.65 | 0.51 |
| q_amended_prereg__detvis | 0.282 | [0.178, 0.389] | -0.010 | [-0.075, +0.054] | 0.53 | 0.12 |
| q_endonly_prereg__detvis | 0.258 | [0.146, 0.371] | -0.033 | [-0.108, +0.040] | 0.50 | -0.00 |
| q_amended_lastvis__detvis | 0.349 | [0.233, 0.463] | +0.057 | [+0.008, +0.124] | 0.60 | 0.54 |
| q_endonly_lastvis__detvis | 0.349 | [0.232, 0.465] | +0.057 | [+0.008, +0.122] | 0.60 | 0.54 |
| q_amended_proposed__detvis | 0.349 | [0.232, 0.465] | +0.057 | [+0.008, +0.124] | 0.60 | 0.54 |
| q_endonly_proposed__detvis | 0.349 | [0.233, 0.467] | +0.057 | [+0.008, +0.122] | 0.60 | 0.54 |
| q_amended_prereg__detgeom | 0.282 | [0.149, 0.426] | -0.010 | [-0.083, +0.068] | 0.53 | -0.02 |
| q_endonly_prereg__detgeom | 0.279 | [0.150, 0.417] | -0.012 | [-0.085, +0.064] | 0.53 | -0.04 |
| q_amended_lastvis__detgeom | 0.399 | [0.244, 0.553] | +0.107 | [+0.019, +0.203] | 0.64 | 0.51 |
| q_endonly_lastvis__detgeom | 0.400 | [0.250, 0.554] | +0.108 | [+0.021, +0.203] | 0.65 | 0.49 |
| q_amended_proposed__detgeom | 0.390 | [0.239, 0.544] | +0.099 | [+0.008, +0.196] | 0.64 | 0.49 |
| q_endonly_proposed__detgeom | 0.392 | [0.237, 0.546] | +0.100 | [+0.011, +0.197] | 0.65 | 0.46 |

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
| q_endonly_proposed | 0.161 | [0.078, 0.250] | +0.000 | [-0.067, +0.061] | 0.71 | -0.02 |
| q_amended_prereg__detvis | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.13 |
| q_endonly_prereg__detvis | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.13 |
| q_amended_lastvis__detvis | 0.142 | [0.067, 0.231] | -0.019 | [-0.086, +0.042] | 0.67 | -0.05 |
| q_endonly_lastvis__detvis | 0.142 | [0.064, 0.231] | -0.019 | [-0.083, +0.042] | 0.67 | -0.05 |
| q_amended_proposed__detvis | 0.142 | [0.067, 0.231] | -0.019 | [-0.089, +0.042] | 0.67 | -0.05 |
| q_endonly_proposed__detvis | 0.142 | [0.064, 0.231] | -0.019 | [-0.086, +0.042] | 0.67 | -0.05 |
| q_amended_prereg__detgeom | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.09 |
| q_endonly_prereg__detgeom | 0.150 | [0.083, 0.222] | -0.011 | [-0.033, +0.000] | 0.65 | -0.09 |
| q_amended_lastvis__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.089, +0.044] | 0.68 | -0.10 |
| q_endonly_lastvis__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.050] | 0.68 | -0.10 |
| q_amended_proposed__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.044] | 0.68 | -0.10 |
| q_endonly_proposed__detgeom | 0.144 | [0.067, 0.233] | -0.017 | [-0.083, +0.050] | 0.68 | -0.10 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.281 | [0.214, 0.347] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_endonly_prereg | 0.281 | [0.214, 0.347] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_amended_lastvis | 0.400 | [0.310, 0.483] | +0.131 | [+0.079, +0.185] | 0.85 | 0.74 |
| q_endonly_lastvis | 0.401 | [0.312, 0.485] | +0.132 | [+0.085, +0.185] | 0.88 | 0.74 |
| q_amended_proposed | 0.400 | [0.311, 0.483] | +0.131 | [+0.081, +0.186] | 0.85 | 0.74 |
| q_endonly_proposed | 0.401 | [0.314, 0.485] | +0.132 | [+0.083, +0.183] | 0.88 | 0.74 |
| q_amended_prereg__detvis | 0.281 | [0.214, 0.344] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_endonly_prereg__detvis | 0.281 | [0.214, 0.344] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_amended_lastvis__detvis | 0.367 | [0.281, 0.450] | +0.097 | [+0.033, +0.163] | 0.73 | 0.57 |
| q_endonly_lastvis__detvis | 0.372 | [0.283, 0.456] | +0.103 | [+0.039, +0.167] | 0.78 | 0.58 |
| q_amended_proposed__detvis | 0.367 | [0.279, 0.451] | +0.097 | [+0.033, +0.163] | 0.73 | 0.57 |
| q_endonly_proposed__detvis | 0.372 | [0.282, 0.458] | +0.103 | [+0.042, +0.167] | 0.78 | 0.58 |
| q_amended_prereg__detgeom | 0.275 | [0.208, 0.342] | +0.006 | [+0.000, +0.017] | 0.53 | 0.14 |
| q_endonly_prereg__detgeom | 0.275 | [0.208, 0.339] | +0.006 | [+0.000, +0.017] | 0.53 | 0.14 |
| q_amended_lastvis__detgeom | 0.350 | [0.253, 0.447] | +0.081 | [+0.031, +0.139] | 0.70 | 0.47 |
| q_endonly_lastvis__detgeom | 0.361 | [0.264, 0.453] | +0.092 | [+0.036, +0.150] | 0.76 | 0.49 |
| q_amended_proposed__detgeom | 0.350 | [0.253, 0.447] | +0.081 | [+0.031, +0.139] | 0.70 | 0.47 |
| q_endonly_proposed__detgeom | 0.361 | [0.267, 0.453] | +0.092 | [+0.036, +0.153] | 0.76 | 0.49 |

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

