# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/det_all_tau0.3_so400m_opt)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.242 | [0.083, 0.428] | -0.014 | [-0.100, +0.061] | 0.48 | -0.09 |
| q_endonly_prereg | 0.242 | [0.083, 0.425] | -0.014 | [-0.100, +0.058] | 0.48 | -0.05 |
| q_amended_lastvis | 0.414 | [0.200, 0.631] | +0.158 | [+0.044, +0.278] | 0.78 | 0.73 |
| q_endonly_lastvis | 0.447 | [0.242, 0.650] | +0.192 | [+0.094, +0.300] | 0.88 | 0.76 |
| q_amended_proposed | 0.414 | [0.197, 0.625] | +0.158 | [+0.050, +0.283] | 0.78 | 0.73 |
| q_endonly_proposed | 0.447 | [0.242, 0.647] | +0.192 | [+0.094, +0.300] | 0.88 | 0.76 |
| q_amended_prereg__detvis | 0.217 | [0.061, 0.406] | -0.039 | [-0.133, +0.039] | 0.43 | -0.08 |
| q_endonly_prereg__detvis | 0.233 | [0.083, 0.417] | -0.022 | [-0.122, +0.061] | 0.52 | -0.12 |
| q_amended_lastvis__detvis | 0.350 | [0.178, 0.528] | +0.094 | [+0.000, +0.211] | 0.65 | 0.65 |
| q_endonly_lastvis__detvis | 0.350 | [0.183, 0.528] | +0.094 | [+0.000, +0.211] | 0.65 | 0.66 |
| q_amended_proposed__detvis | 0.350 | [0.183, 0.522] | +0.094 | [+0.017, +0.211] | 0.65 | 0.65 |
| q_endonly_proposed__detvis | 0.350 | [0.178, 0.522] | +0.094 | [+0.000, +0.211] | 0.65 | 0.66 |
| q_amended_prereg__detgeom | 0.222 | [0.056, 0.422] | -0.033 | [-0.139, +0.061] | 0.50 | -0.11 |
| q_endonly_prereg__detgeom | 0.233 | [0.067, 0.428] | -0.022 | [-0.128, +0.078] | 0.57 | -0.09 |
| q_amended_lastvis__detgeom | 0.331 | [0.125, 0.556] | +0.075 | [-0.022, +0.203] | 0.62 | 0.34 |
| q_endonly_lastvis__detgeom | 0.331 | [0.133, 0.553] | +0.075 | [-0.022, +0.200] | 0.62 | 0.29 |
| q_amended_proposed__detgeom | 0.331 | [0.131, 0.550] | +0.075 | [-0.022, +0.200] | 0.62 | 0.32 |
| q_endonly_proposed__detgeom | 0.331 | [0.128, 0.556] | +0.075 | [-0.025, +0.203] | 0.62 | 0.26 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_lastvis | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_proposed | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_proposed | 0.167 | [0.089, 0.250] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg__detvis | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_endonly_lastvis__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_amended_proposed__detvis | 0.161 | [0.083, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_endonly_proposed__detvis | 0.161 | [0.089, 0.244] | +0.000 | [-0.039, +0.044] | 0.67 | 0.10 |
| q_amended_prereg__detgeom | 0.161 | [0.094, 0.233] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_endonly_prereg__detgeom | 0.161 | [0.094, 0.228] | +0.000 | [+0.000, +0.000] | 0.67 | nan |
| q_amended_lastvis__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_lastvis__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_amended_proposed__detgeom | 0.167 | [0.089, 0.256] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |
| q_endonly_proposed__detgeom | 0.167 | [0.089, 0.250] | +0.006 | [-0.033, +0.050] | 0.68 | 0.03 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.342, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.269 | [0.208, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis | 0.385 | [0.297, 0.469] | +0.115 | [+0.064, +0.172] | 0.79 | 0.64 |
| q_endonly_lastvis | 0.379 | [0.289, 0.467] | +0.110 | [+0.054, +0.171] | 0.78 | 0.62 |
| q_amended_proposed | 0.385 | [0.297, 0.467] | +0.115 | [+0.064, +0.171] | 0.79 | 0.64 |
| q_endonly_proposed | 0.379 | [0.286, 0.465] | +0.110 | [+0.056, +0.169] | 0.78 | 0.62 |
| q_amended_prereg__detvis | 0.269 | [0.206, 0.331] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detvis | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detvis | 0.390 | [0.303, 0.474] | +0.121 | [+0.071, +0.176] | 0.82 | 0.65 |
| q_endonly_lastvis__detvis | 0.385 | [0.290, 0.469] | +0.115 | [+0.061, +0.174] | 0.81 | 0.63 |
| q_amended_proposed__detvis | 0.390 | [0.303, 0.472] | +0.121 | [+0.071, +0.176] | 0.82 | 0.65 |
| q_endonly_proposed__detvis | 0.385 | [0.292, 0.472] | +0.115 | [+0.061, +0.172] | 0.81 | 0.63 |
| q_amended_prereg__detgeom | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_endonly_prereg__detgeom | 0.269 | [0.206, 0.333] | +0.000 | [+0.000, +0.000] | 0.52 | nan |
| q_amended_lastvis__detgeom | 0.358 | [0.267, 0.450] | +0.089 | [+0.036, +0.150] | 0.73 | 0.51 |
| q_endonly_lastvis__detgeom | 0.364 | [0.272, 0.456] | +0.094 | [+0.033, +0.156] | 0.75 | 0.50 |
| q_amended_proposed__detgeom | 0.358 | [0.267, 0.447] | +0.089 | [+0.033, +0.150] | 0.73 | 0.51 |
| q_endonly_proposed__detgeom | 0.364 | [0.272, 0.450] | +0.094 | [+0.036, +0.158] | 0.75 | 0.50 |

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

