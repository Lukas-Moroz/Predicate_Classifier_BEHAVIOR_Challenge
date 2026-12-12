# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.231 | [0.083, 0.400] | -0.025 | [-0.106, +0.039] | 0.42 | 0.10 |
| q_endonly_prereg | 0.275 | [0.111, 0.458] | +0.019 | [-0.078, +0.103] | 0.52 | 0.18 |
| q_amended_lastvis | 0.206 | [0.044, 0.392] | -0.050 | [-0.144, +0.036] | 0.40 | 0.00 |
| q_endonly_lastvis | 0.256 | [0.078, 0.456] | +0.000 | [-0.114, +0.100] | 0.53 | 0.15 |
| q_amended_proposed | 0.206 | [0.042, 0.389] | -0.050 | [-0.144, +0.036] | 0.40 | -0.05 |
| q_endonly_proposed | 0.222 | [0.042, 0.433] | -0.033 | [-0.136, +0.061] | 0.43 | 0.11 |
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
| q_amended_prereg | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.044] | 0.68 | 0.07 |
| q_endonly_prereg | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.042] | 0.68 | 0.07 |
| q_amended_lastvis | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.042] | 0.68 | 0.05 |
| q_endonly_lastvis | 0.175 | [0.100, 0.253] | +0.014 | [-0.014, +0.044] | 0.68 | 0.05 |
| q_amended_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.008, +0.061] | 0.71 | 0.09 |
| q_endonly_proposed | 0.186 | [0.106, 0.275] | +0.025 | [-0.008, +0.061] | 0.71 | 0.09 |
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
| q_amended_prereg | 0.297 | [0.203, 0.392] | +0.028 | [-0.028, +0.086] | 0.51 | 0.28 |
| q_endonly_prereg | 0.311 | [0.206, 0.417] | +0.042 | [-0.028, +0.117] | 0.57 | 0.26 |
| q_amended_lastvis | 0.292 | [0.192, 0.392] | +0.022 | [-0.033, +0.081] | 0.50 | 0.35 |
| q_endonly_lastvis | 0.300 | [0.200, 0.400] | +0.031 | [-0.028, +0.086] | 0.55 | 0.18 |
| q_amended_proposed | 0.292 | [0.200, 0.383] | +0.022 | [-0.029, +0.078] | 0.51 | 0.30 |
| q_endonly_proposed | 0.287 | [0.192, 0.383] | +0.018 | [-0.032, +0.072] | 0.51 | 0.12 |
| q_amended_prereg__detvis | 0.290 | [0.206, 0.376] | +0.021 | [-0.036, +0.079] | 0.53 | 0.05 |
| q_endonly_prereg__detvis | 0.294 | [0.200, 0.392] | +0.025 | [-0.046, +0.103] | 0.53 | 0.07 |
| q_amended_lastvis__detvis | 0.307 | [0.219, 0.392] | +0.038 | [-0.010, +0.089] | 0.60 | 0.17 |
| q_endonly_lastvis__detvis | 0.307 | [0.219, 0.390] | +0.038 | [-0.010, +0.089] | 0.60 | 0.12 |
| q_amended_proposed__detvis | 0.315 | [0.236, 0.392] | +0.046 | [-0.000, +0.096] | 0.64 | 0.16 |
| q_endonly_proposed__detvis | 0.315 | [0.236, 0.393] | +0.046 | [-0.001, +0.094] | 0.64 | 0.09 |
| q_amended_prereg__detgeom | 0.306 | [0.221, 0.392] | +0.036 | [-0.018, +0.088] | 0.61 | 0.16 |
| q_endonly_prereg__detgeom | 0.301 | [0.217, 0.387] | +0.032 | [-0.022, +0.085] | 0.59 | 0.09 |
| q_amended_lastvis__detgeom | 0.276 | [0.188, 0.365] | +0.007 | [-0.051, +0.064] | 0.53 | -0.04 |
| q_endonly_lastvis__detgeom | 0.279 | [0.188, 0.371] | +0.010 | [-0.049, +0.067] | 0.57 | -0.12 |
| q_amended_proposed__detgeom | 0.264 | [0.181, 0.351] | -0.006 | [-0.060, +0.044] | 0.51 | -0.08 |
| q_endonly_proposed__detgeom | 0.279 | [0.188, 0.367] | +0.010 | [-0.050, +0.067] | 0.57 | -0.14 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.450]; Perfect 0.550 [0.350, 0.750]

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
| q_endonly_lastvis__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_proposed__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_proposed__detvis | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_prereg__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_prereg__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_lastvis__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_lastvis__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_amended_proposed__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |
| q_endonly_proposed__detgeom | 0.283 | [0.150, 0.433] | -0.017 | [-0.050, +0.000] | 0.73 | -0.09 |

