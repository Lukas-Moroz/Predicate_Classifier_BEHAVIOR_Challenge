# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_tau0.2_base_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.271 | [0.161, 0.385] | -0.021 | [-0.079, +0.036] | 0.49 | -0.02 |
| q_endonly_prereg | 0.265 | [0.147, 0.393] | -0.026 | [-0.092, +0.038] | 0.49 | -0.06 |
| q_amended_lastvis | 0.440 | [0.299, 0.571] | +0.149 | [+0.081, +0.228] | 0.74 | 0.45 |
| q_endonly_lastvis | 0.438 | [0.300, 0.575] | +0.146 | [+0.075, +0.225] | 0.72 | 0.34 |
| q_amended_proposed | 0.424 | [0.286, 0.558] | +0.132 | [+0.067, +0.208] | 0.71 | 0.44 |
| q_endonly_proposed | 0.421 | [0.283, 0.554] | +0.129 | [+0.060, +0.208] | 0.69 | 0.32 |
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
| q_amended_lastvis | 0.362 | [0.267, 0.454] | +0.093 | [+0.025, +0.158] | 0.76 | 0.73 |
| q_endonly_lastvis | 0.367 | [0.268, 0.460] | +0.097 | [+0.028, +0.164] | 0.80 | 0.72 |
| q_amended_proposed | 0.362 | [0.268, 0.454] | +0.093 | [+0.026, +0.160] | 0.76 | 0.73 |
| q_endonly_proposed | 0.367 | [0.269, 0.461] | +0.097 | [+0.028, +0.163] | 0.80 | 0.72 |
| q_amended_prereg__detvis | 0.281 | [0.214, 0.344] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_endonly_prereg__detvis | 0.281 | [0.214, 0.344] | +0.011 | [+0.000, +0.028] | 0.53 | 0.20 |
| q_amended_lastvis__detvis | 0.376 | [0.294, 0.453] | +0.107 | [+0.054, +0.167] | 0.78 | 0.63 |
| q_endonly_lastvis__detvis | 0.382 | [0.297, 0.461] | +0.113 | [+0.061, +0.168] | 0.82 | 0.63 |
| q_amended_proposed__detvis | 0.376 | [0.293, 0.454] | +0.107 | [+0.054, +0.165] | 0.78 | 0.63 |
| q_endonly_proposed__detvis | 0.382 | [0.294, 0.461] | +0.113 | [+0.061, +0.169] | 0.82 | 0.63 |
| q_amended_prereg__detgeom | 0.275 | [0.208, 0.342] | +0.006 | [+0.000, +0.017] | 0.53 | 0.14 |
| q_endonly_prereg__detgeom | 0.275 | [0.208, 0.339] | +0.006 | [+0.000, +0.017] | 0.53 | 0.14 |
| q_amended_lastvis__detgeom | 0.342 | [0.253, 0.433] | +0.072 | [+0.025, +0.128] | 0.68 | 0.57 |
| q_endonly_lastvis__detgeom | 0.361 | [0.272, 0.447] | +0.092 | [+0.039, +0.150] | 0.77 | 0.58 |
| q_amended_proposed__detgeom | 0.342 | [0.253, 0.431] | +0.072 | [+0.025, +0.128] | 0.68 | 0.57 |
| q_endonly_proposed__detgeom | 0.361 | [0.272, 0.450] | +0.092 | [+0.039, +0.150] | 0.77 | 0.58 |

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

