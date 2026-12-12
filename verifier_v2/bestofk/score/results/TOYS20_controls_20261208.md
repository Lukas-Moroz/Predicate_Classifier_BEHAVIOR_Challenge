# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_controls, /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch2_controls, /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/toys_new_controls)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 5 of 20
- Random 0.292 [0.189, 0.397]; Perfect 0.500 [0.350, 0.642]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.325 | [0.215, 0.439] | +0.033 | [-0.053, +0.121] | 0.55 | 0.43 |
| q_amended_prereg__vis | 0.300 | [0.199, 0.400] | +0.008 | [-0.064, +0.076] | 0.53 | 0.39 |
| q_endonly_lastvis__vis | 0.386 | [0.251, 0.514] | +0.094 | [+0.026, +0.179] | 0.62 | 0.25 |
| q_amended_lastvis__vis | 0.386 | [0.256, 0.517] | +0.094 | [+0.026, +0.178] | 0.62 | 0.40 |
| q_endonly_proposed__vis | 0.386 | [0.256, 0.518] | +0.094 | [+0.026, +0.175] | 0.62 | 0.25 |
| q_amended_proposed__vis | 0.386 | [0.254, 0.515] | +0.094 | [+0.026, +0.178] | 0.62 | 0.40 |
| q_endonly_prereg__geom | 0.358 | [0.236, 0.483] | +0.067 | [-0.011, +0.156] | 0.58 | 0.42 |
| q_amended_prereg__geom | 0.358 | [0.233, 0.481] | +0.067 | [-0.011, +0.153] | 0.58 | 0.43 |
| q_endonly_lastvis__geom | 0.453 | [0.300, 0.603] | +0.161 | [+0.086, +0.244] | 0.77 | 0.88 |
| q_amended_lastvis__geom | 0.469 | [0.319, 0.614] | +0.178 | [+0.106, +0.258] | 0.84 | 0.90 |
| q_endonly_proposed__geom | 0.453 | [0.303, 0.600] | +0.161 | [+0.086, +0.244] | 0.77 | 0.88 |
| q_amended_proposed__geom | 0.469 | [0.319, 0.614] | +0.178 | [+0.108, +0.258] | 0.84 | 0.90 |

## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.233]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.219 | [0.114, 0.344] | +0.058 | [-0.014, +0.142] | 0.77 | 0.48 |
| q_amended_prereg__vis | 0.219 | [0.111, 0.342] | +0.058 | [-0.011, +0.142] | 0.77 | 0.49 |
| q_endonly_lastvis__vis | 0.192 | [0.111, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_amended_lastvis__vis | 0.192 | [0.111, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_endonly_proposed__vis | 0.192 | [0.111, 0.281] | +0.031 | [+0.000, +0.078] | 0.72 | 0.34 |
| q_amended_proposed__vis | 0.192 | [0.111, 0.281] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_endonly_prereg__geom | 0.303 | [0.172, 0.442] | +0.142 | [+0.064, +0.231] | 0.91 | 0.65 |
| q_amended_prereg__geom | 0.303 | [0.175, 0.444] | +0.142 | [+0.064, +0.228] | 0.91 | 0.65 |
| q_endonly_lastvis__geom | 0.319 | [0.186, 0.458] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_amended_lastvis__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_endonly_proposed__geom | 0.319 | [0.181, 0.461] | +0.158 | [+0.078, +0.247] | 0.96 | 0.73 |
| q_amended_proposed__geom | 0.319 | [0.186, 0.461] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |

## preparing_lunch_box: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 2 of 20
- Random 0.269 [0.206, 0.333]; Perfect 0.425 [0.350, 0.500]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.319 | [0.231, 0.408] | +0.050 | [+0.011, +0.092] | 0.67 | 0.38 |
| q_amended_prereg__vis | 0.319 | [0.231, 0.408] | +0.050 | [+0.011, +0.094] | 0.67 | 0.38 |
| q_endonly_lastvis__vis | 0.306 | [0.219, 0.397] | +0.036 | [-0.014, +0.097] | 0.61 | 0.07 |
| q_amended_lastvis__vis | 0.306 | [0.219, 0.397] | +0.036 | [-0.014, +0.094] | 0.61 | 0.14 |
| q_endonly_proposed__vis | 0.306 | [0.217, 0.397] | +0.036 | [-0.014, +0.097] | 0.61 | 0.07 |
| q_amended_proposed__vis | 0.306 | [0.219, 0.397] | +0.036 | [-0.014, +0.094] | 0.61 | 0.14 |
| q_endonly_prereg__geom | 0.310 | [0.231, 0.390] | +0.040 | [+0.015, +0.068] | 0.64 | 0.46 |
| q_amended_prereg__geom | 0.310 | [0.231, 0.390] | +0.040 | [+0.017, +0.068] | 0.64 | 0.46 |
| q_endonly_lastvis__geom | 0.415 | [0.332, 0.494] | +0.146 | [+0.100, +0.194] | 0.94 | 0.93 |
| q_amended_lastvis__geom | 0.421 | [0.342, 0.496] | +0.151 | [+0.108, +0.200] | 0.97 | 0.96 |
| q_endonly_proposed__geom | 0.415 | [0.332, 0.492] | +0.146 | [+0.101, +0.196] | 0.94 | 0.93 |
| q_amended_proposed__geom | 0.421 | [0.342, 0.492] | +0.151 | [+0.108, +0.199] | 0.97 | 0.96 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.450]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

