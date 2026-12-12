# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_tau0.3_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.271 | [0.154, 0.392] | -0.021 | [-0.083, +0.040] | 0.51 | 0.04 |
| q_endonly_prereg | 0.271 | [0.153, 0.397] | -0.021 | [-0.086, +0.042] | 0.51 | 0.05 |
| q_amended_lastvis | 0.436 | [0.286, 0.579] | +0.144 | [+0.074, +0.225] | 0.74 | 0.66 |
| q_endonly_lastvis | 0.453 | [0.311, 0.592] | +0.161 | [+0.094, +0.237] | 0.79 | 0.63 |
| q_amended_proposed | 0.436 | [0.286, 0.582] | +0.144 | [+0.074, +0.222] | 0.74 | 0.65 |
| q_endonly_proposed | 0.453 | [0.308, 0.589] | +0.161 | [+0.093, +0.237] | 0.79 | 0.63 |
| q_amended_prereg__detvis | 0.258 | [0.142, 0.383] | -0.033 | [-0.100, +0.031] | 0.48 | 0.12 |
| q_endonly_prereg__detvis | 0.267 | [0.150, 0.386] | -0.025 | [-0.094, +0.042] | 0.51 | 0.07 |
| q_amended_lastvis__detvis | 0.349 | [0.233, 0.463] | +0.057 | [+0.008, +0.124] | 0.60 | 0.54 |
| q_endonly_lastvis__detvis | 0.349 | [0.232, 0.465] | +0.057 | [+0.008, +0.122] | 0.60 | 0.54 |
| q_amended_proposed__detvis | 0.349 | [0.232, 0.465] | +0.057 | [+0.008, +0.124] | 0.60 | 0.54 |
| q_endonly_proposed__detvis | 0.349 | [0.233, 0.467] | +0.057 | [+0.008, +0.122] | 0.60 | 0.54 |
| q_amended_prereg__detgeom | 0.286 | [0.150, 0.428] | -0.006 | [-0.075, +0.064] | 0.55 | 0.09 |
| q_endonly_prereg__detgeom | 0.292 | [0.161, 0.425] | +0.000 | [-0.072, +0.067] | 0.58 | 0.08 |
| q_amended_lastvis__detgeom | 0.403 | [0.247, 0.558] | +0.111 | [+0.032, +0.201] | 0.66 | 0.46 |
| q_endonly_lastvis__detgeom | 0.403 | [0.251, 0.558] | +0.111 | [+0.032, +0.201] | 0.66 | 0.40 |
| q_amended_proposed__detgeom | 0.403 | [0.253, 0.556] | +0.111 | [+0.032, +0.201] | 0.66 | 0.44 |
| q_endonly_proposed__detgeom | 0.403 | [0.250, 0.560] | +0.111 | [+0.035, +0.201] | 0.66 | 0.38 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_lastvis | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_proposed | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_proposed | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis__detvis | 0.161 | [0.089, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_endonly_lastvis__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_amended_proposed__detvis | 0.161 | [0.089, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_endonly_proposed__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_amended_prereg__detgeom | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg__detgeom | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_lastvis__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_proposed__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_proposed__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis | 0.385 | [0.297, 0.468] | +0.115 | [+0.063, +0.172] | 0.79 | 0.64 |
| q_endonly_lastvis | 0.379 | [0.286, 0.467] | +0.110 | [+0.054, +0.169] | 0.78 | 0.62 |
| q_amended_proposed | 0.385 | [0.297, 0.468] | +0.115 | [+0.064, +0.172] | 0.79 | 0.64 |
| q_endonly_proposed | 0.379 | [0.289, 0.467] | +0.110 | [+0.054, +0.167] | 0.78 | 0.62 |
| q_amended_prereg__detvis | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detvis | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detvis | 0.390 | [0.304, 0.475] | +0.121 | [+0.071, +0.178] | 0.82 | 0.65 |
| q_endonly_lastvis__detvis | 0.385 | [0.292, 0.472] | +0.115 | [+0.061, +0.172] | 0.81 | 0.63 |
| q_amended_proposed__detvis | 0.390 | [0.301, 0.475] | +0.121 | [+0.071, +0.175] | 0.82 | 0.65 |
| q_endonly_proposed__detvis | 0.385 | [0.289, 0.472] | +0.115 | [+0.061, +0.174] | 0.81 | 0.63 |
| q_amended_prereg__detgeom | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detgeom | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detgeom | 0.358 | [0.267, 0.450] | +0.089 | [+0.033, +0.150] | 0.73 | 0.51 |
| q_endonly_lastvis__detgeom | 0.364 | [0.267, 0.453] | +0.094 | [+0.036, +0.158] | 0.75 | 0.50 |
| q_amended_proposed__detgeom | 0.358 | [0.267, 0.450] | +0.089 | [+0.033, +0.150] | 0.73 | 0.51 |
| q_endonly_proposed__detgeom | 0.364 | [0.272, 0.453] | +0.094 | [+0.033, +0.158] | 0.75 | 0.50 |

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

