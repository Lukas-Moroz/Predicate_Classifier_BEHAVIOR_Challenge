# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_controls, /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch2_controls)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 10
- Random 0.256 [0.128, 0.395]; Perfect 0.467 [0.267, 0.650]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.250 | [0.139, 0.372] | -0.006 | [-0.122, +0.111] | 0.47 | 0.37 |
| q_amended_prereg__vis | 0.256 | [0.139, 0.378] | +0.000 | [-0.122, +0.111] | 0.50 | 0.37 |
| q_endonly_lastvis__vis | 0.339 | [0.172, 0.522] | +0.083 | [+0.000, +0.194] | 0.63 | 0.10 |
| q_amended_lastvis__vis | 0.339 | [0.167, 0.517] | +0.083 | [+0.000, +0.194] | 0.63 | 0.17 |
| q_endonly_proposed__vis | 0.339 | [0.167, 0.517] | +0.083 | [+0.000, +0.222] | 0.63 | 0.10 |
| q_amended_proposed__vis | 0.339 | [0.161, 0.517] | +0.083 | [+0.000, +0.222] | 0.63 | 0.17 |
| q_endonly_prereg__geom | 0.300 | [0.156, 0.450] | +0.044 | [-0.022, +0.128] | 0.53 | 0.34 |
| q_amended_prereg__geom | 0.300 | [0.156, 0.450] | +0.044 | [-0.022, +0.128] | 0.53 | 0.34 |
| q_endonly_lastvis__geom | 0.417 | [0.217, 0.633] | +0.161 | [+0.061, +0.278] | 0.75 | 0.80 |
| q_amended_lastvis__geom | 0.450 | [0.250, 0.650] | +0.194 | [+0.100, +0.300] | 0.90 | 0.83 |
| q_endonly_proposed__geom | 0.417 | [0.217, 0.617] | +0.161 | [+0.061, +0.278] | 0.75 | 0.80 |
| q_amended_proposed__geom | 0.450 | [0.250, 0.634] | +0.194 | [+0.100, +0.300] | 0.90 | 0.83 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.228]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.219 | [0.114, 0.344] | +0.058 | [-0.014, +0.142] | 0.77 | 0.48 |
| q_amended_prereg__vis | 0.219 | [0.114, 0.344] | +0.058 | [-0.011, +0.139] | 0.77 | 0.49 |
| q_endonly_lastvis__vis | 0.192 | [0.108, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_amended_lastvis__vis | 0.192 | [0.111, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_endonly_proposed__vis | 0.192 | [0.111, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_amended_proposed__vis | 0.192 | [0.111, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_endonly_prereg__geom | 0.303 | [0.172, 0.442] | +0.142 | [+0.061, +0.228] | 0.91 | 0.65 |
| q_amended_prereg__geom | 0.303 | [0.175, 0.444] | +0.142 | [+0.064, +0.228] | 0.91 | 0.65 |
| q_endonly_lastvis__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_amended_lastvis__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.247] | 0.96 | 0.73 |
| q_endonly_proposed__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_amended_proposed__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.331]; Perfect 0.425 [0.350, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.319 | [0.231, 0.408] | +0.050 | [+0.011, +0.092] | 0.67 | 0.38 |
| q_amended_prereg__vis | 0.319 | [0.231, 0.408] | +0.050 | [+0.011, +0.092] | 0.67 | 0.38 |
| q_endonly_lastvis__vis | 0.306 | [0.219, 0.394] | +0.036 | [-0.014, +0.094] | 0.61 | 0.07 |
| q_amended_lastvis__vis | 0.306 | [0.219, 0.397] | +0.036 | [-0.014, +0.094] | 0.61 | 0.14 |
| q_endonly_proposed__vis | 0.306 | [0.219, 0.397] | +0.036 | [-0.014, +0.097] | 0.61 | 0.07 |
| q_amended_proposed__vis | 0.306 | [0.217, 0.400] | +0.036 | [-0.014, +0.097] | 0.61 | 0.14 |
| q_endonly_prereg__geom | 0.310 | [0.231, 0.392] | +0.040 | [+0.017, +0.068] | 0.64 | 0.46 |
| q_amended_prereg__geom | 0.310 | [0.231, 0.389] | +0.040 | [+0.015, +0.068] | 0.64 | 0.46 |
| q_endonly_lastvis__geom | 0.415 | [0.332, 0.492] | +0.146 | [+0.100, +0.196] | 0.94 | 0.93 |
| q_amended_lastvis__geom | 0.421 | [0.342, 0.496] | +0.151 | [+0.110, +0.199] | 0.97 | 0.96 |
| q_endonly_proposed__geom | 0.415 | [0.333, 0.492] | +0.146 | [+0.100, +0.194] | 0.94 | 0.93 |
| q_amended_proposed__geom | 0.421 | [0.342, 0.496] | +0.151 | [+0.108, +0.200] | 0.97 | 0.96 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.433]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

