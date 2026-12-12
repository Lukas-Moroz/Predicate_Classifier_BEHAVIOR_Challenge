# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_tau0.3_base_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.261 | [0.144, 0.381] | -0.031 | [-0.097, +0.036] | 0.49 | 0.08 |
| q_endonly_prereg | 0.267 | [0.150, 0.392] | -0.025 | [-0.094, +0.039] | 0.53 | 0.04 |
| q_amended_lastvis | 0.419 | [0.278, 0.554] | +0.128 | [+0.063, +0.207] | 0.72 | 0.47 |
| q_endonly_lastvis | 0.417 | [0.275, 0.558] | +0.125 | [+0.057, +0.204] | 0.70 | 0.41 |
| q_amended_proposed | 0.419 | [0.281, 0.561] | +0.128 | [+0.063, +0.204] | 0.72 | 0.46 |
| q_endonly_proposed | 0.417 | [0.275, 0.554] | +0.125 | [+0.057, +0.204] | 0.70 | 0.39 |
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
| q_amended_lastvis | 0.389 | [0.294, 0.479] | +0.119 | [+0.068, +0.176] | 0.82 | 0.64 |
| q_endonly_lastvis | 0.383 | [0.283, 0.478] | +0.114 | [+0.060, +0.172] | 0.80 | 0.61 |
| q_amended_proposed | 0.389 | [0.294, 0.478] | +0.119 | [+0.068, +0.176] | 0.82 | 0.64 |
| q_endonly_proposed | 0.383 | [0.286, 0.479] | +0.114 | [+0.058, +0.171] | 0.80 | 0.61 |
| q_amended_prereg__detvis | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detvis | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detvis | 0.385 | [0.294, 0.471] | +0.115 | [+0.064, +0.172] | 0.79 | 0.67 |
| q_endonly_lastvis__detvis | 0.379 | [0.283, 0.469] | +0.110 | [+0.054, +0.168] | 0.78 | 0.65 |
| q_amended_proposed__detvis | 0.385 | [0.292, 0.471] | +0.115 | [+0.064, +0.171] | 0.79 | 0.67 |
| q_endonly_proposed__detvis | 0.379 | [0.282, 0.469] | +0.110 | [+0.054, +0.169] | 0.78 | 0.65 |
| q_amended_prereg__detgeom | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detgeom | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detgeom | 0.353 | [0.258, 0.447] | +0.083 | [+0.028, +0.144] | 0.70 | 0.55 |
| q_endonly_lastvis__detgeom | 0.358 | [0.261, 0.450] | +0.089 | [+0.028, +0.153] | 0.72 | 0.53 |
| q_amended_proposed__detgeom | 0.353 | [0.258, 0.444] | +0.083 | [+0.028, +0.144] | 0.70 | 0.55 |
| q_endonly_proposed__detgeom | 0.358 | [0.264, 0.450] | +0.089 | [+0.028, +0.153] | 0.72 | 0.53 |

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

