# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all20_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.307 | [0.176, 0.444] | +0.015 | [-0.051, +0.083] | 0.51 | 0.08 |
| q_endonly_prereg | 0.304 | [0.176, 0.438] | +0.013 | [-0.049, +0.067] | 0.51 | 0.13 |
| q_amended_lastvis | 0.294 | [0.158, 0.438] | +0.003 | [-0.072, +0.075] | 0.50 | 0.05 |
| q_endonly_lastvis | 0.294 | [0.165, 0.433] | +0.003 | [-0.065, +0.065] | 0.52 | 0.15 |
| q_amended_proposed | 0.332 | [0.187, 0.478] | +0.040 | [-0.042, +0.129] | 0.53 | 0.06 |
| q_endonly_proposed | 0.315 | [0.179, 0.457] | +0.024 | [-0.050, +0.103] | 0.49 | 0.19 |
| q_amended_prereg__detvis | 0.253 | [0.151, 0.358] | -0.039 | [-0.094, +0.010] | 0.46 | -0.10 |
| q_endonly_prereg__detvis | 0.253 | [0.151, 0.357] | -0.039 | [-0.093, +0.010] | 0.46 | -0.10 |
| q_amended_lastvis__detvis | 0.292 | [0.189, 0.394] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_lastvis__detvis | 0.292 | [0.189, 0.394] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_proposed__detvis | 0.292 | [0.189, 0.394] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_proposed__detvis | 0.292 | [0.192, 0.394] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_prereg__detgeom | 0.250 | [0.129, 0.375] | -0.042 | [-0.115, +0.036] | 0.38 | 0.02 |
| q_endonly_prereg__detgeom | 0.271 | [0.154, 0.396] | -0.021 | [-0.093, +0.054] | 0.40 | 0.10 |
| q_amended_lastvis__detgeom | 0.296 | [0.163, 0.438] | +0.004 | [-0.076, +0.099] | 0.47 | 0.20 |
| q_endonly_lastvis__detgeom | 0.296 | [0.167, 0.433] | +0.004 | [-0.076, +0.099] | 0.47 | 0.21 |
| q_amended_proposed__detgeom | 0.296 | [0.167, 0.433] | +0.004 | [-0.076, +0.096] | 0.47 | 0.16 |
| q_endonly_proposed__detgeom | 0.296 | [0.167, 0.438] | +0.004 | [-0.078, +0.096] | 0.47 | 0.16 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.044] | 0.68 | 0.07 |
| q_endonly_prereg | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.044] | 0.68 | 0.07 |
| q_amended_lastvis | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.042] | 0.68 | 0.05 |
| q_endonly_lastvis | 0.175 | [0.100, 0.250] | +0.014 | [-0.014, +0.044] | 0.68 | 0.05 |
| q_amended_proposed | 0.186 | [0.103, 0.275] | +0.025 | [-0.006, +0.061] | 0.71 | 0.09 |
| q_endonly_proposed | 0.186 | [0.105, 0.275] | +0.025 | [-0.008, +0.061] | 0.71 | 0.09 |
| q_amended_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | 0.09 |
| q_endonly_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | 0.09 |
| q_amended_lastvis__detvis | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_lastvis__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_proposed__detvis | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_proposed__detvis | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_prereg__detgeom | 0.181 | [0.094, 0.275] | +0.019 | [-0.031, +0.078] | 0.68 | 0.15 |
| q_endonly_prereg__detgeom | 0.181 | [0.092, 0.275] | +0.019 | [-0.031, +0.078] | 0.68 | 0.15 |
| q_amended_lastvis__detgeom | 0.181 | [0.094, 0.278] | +0.019 | [-0.033, +0.081] | 0.68 | 0.12 |
| q_endonly_lastvis__detgeom | 0.181 | [0.094, 0.272] | +0.019 | [-0.031, +0.078] | 0.68 | 0.12 |
| q_amended_proposed__detgeom | 0.181 | [0.094, 0.272] | +0.019 | [-0.022, +0.058] | 0.68 | 0.14 |
| q_endonly_proposed__detgeom | 0.181 | [0.094, 0.275] | +0.019 | [-0.022, +0.061] | 0.68 | 0.14 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.297 | [0.203, 0.392] | +0.028 | [-0.028, +0.083] | 0.51 | 0.28 |
| q_endonly_prereg | 0.311 | [0.206, 0.417] | +0.042 | [-0.028, +0.117] | 0.57 | 0.26 |
| q_amended_lastvis | 0.292 | [0.192, 0.392] | +0.022 | [-0.036, +0.081] | 0.50 | 0.35 |
| q_endonly_lastvis | 0.300 | [0.200, 0.400] | +0.031 | [-0.025, +0.086] | 0.55 | 0.18 |
| q_amended_proposed | 0.292 | [0.200, 0.388] | +0.022 | [-0.028, +0.075] | 0.51 | 0.30 |
| q_endonly_proposed | 0.287 | [0.192, 0.383] | +0.018 | [-0.032, +0.069] | 0.51 | 0.12 |
| q_amended_prereg__detvis | 0.290 | [0.207, 0.375] | +0.021 | [-0.037, +0.078] | 0.53 | 0.05 |
| q_endonly_prereg__detvis | 0.294 | [0.201, 0.388] | +0.025 | [-0.046, +0.100] | 0.53 | 0.07 |
| q_amended_lastvis__detvis | 0.307 | [0.221, 0.392] | +0.038 | [-0.008, +0.089] | 0.60 | 0.17 |
| q_endonly_lastvis__detvis | 0.307 | [0.219, 0.393] | +0.038 | [-0.010, +0.089] | 0.60 | 0.12 |
| q_amended_proposed__detvis | 0.315 | [0.233, 0.393] | +0.046 | [-0.000, +0.096] | 0.64 | 0.16 |
| q_endonly_proposed__detvis | 0.315 | [0.235, 0.392] | +0.046 | [+0.000, +0.094] | 0.64 | 0.09 |
| q_amended_prereg__detgeom | 0.306 | [0.224, 0.389] | +0.036 | [-0.019, +0.089] | 0.61 | 0.16 |
| q_endonly_prereg__detgeom | 0.301 | [0.218, 0.385] | +0.032 | [-0.024, +0.085] | 0.59 | 0.09 |
| q_amended_lastvis__detgeom | 0.276 | [0.186, 0.367] | +0.007 | [-0.053, +0.064] | 0.53 | -0.04 |
| q_endonly_lastvis__detgeom | 0.279 | [0.188, 0.367] | +0.010 | [-0.049, +0.067] | 0.57 | -0.12 |
| q_amended_proposed__detgeom | 0.264 | [0.175, 0.351] | -0.006 | [-0.060, +0.043] | 0.51 | -0.08 |
| q_endonly_proposed__detgeom | 0.279 | [0.192, 0.367] | +0.010 | [-0.049, +0.067] | 0.57 | -0.14 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.433]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_prereg | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_lastvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_lastvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_proposed | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_proposed | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_prereg__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_prereg__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_lastvis__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_lastvis__detvis | 0.283 | [0.150, 0.417] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_proposed__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_proposed__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_prereg__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_prereg__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_lastvis__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_lastvis__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_proposed__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_proposed__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |

