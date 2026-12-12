# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/batch1_controls)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## picking_up_toys: 0 scenes with 3 attempts; left out (fewer attempts): {301: 1, 302: 1, 303: 1, 304: 1, 305: 1, 306: 1, 307: 1, 308: 1}
## picking_up_trash: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 9 of 20
- Random 0.161 [0.094, 0.233]; Perfect 0.333 [0.200, 0.467]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.219 | [0.111, 0.342] | +0.058 | [-0.011, +0.142] | 0.77 | 0.48 |
| q_amended_prereg__vis | 0.219 | [0.108, 0.344] | +0.058 | [-0.011, +0.139] | 0.77 | 0.49 |
| q_endonly_lastvis__vis | 0.192 | [0.108, 0.278] | +0.031 | [+0.000, +0.078] | 0.72 | 0.34 |
| q_amended_lastvis__vis | 0.192 | [0.111, 0.281] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_endonly_proposed__vis | 0.192 | [0.111, 0.278] | +0.031 | [+0.000, +0.081] | 0.72 | 0.34 |
| q_amended_proposed__vis | 0.192 | [0.111, 0.281] | +0.031 | [+0.000, +0.078] | 0.72 | 0.34 |
| q_endonly_prereg__geom | 0.303 | [0.175, 0.442] | +0.142 | [+0.064, +0.228] | 0.91 | 0.65 |
| q_amended_prereg__geom | 0.303 | [0.169, 0.442] | +0.142 | [+0.064, +0.228] | 0.91 | 0.65 |
| q_endonly_lastvis__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_amended_lastvis__geom | 0.319 | [0.181, 0.464] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_endonly_proposed__geom | 0.319 | [0.183, 0.464] | +0.158 | [+0.078, +0.244] | 0.96 | 0.73 |
| q_amended_proposed__geom | 0.319 | [0.183, 0.461] | +0.158 | [+0.078, +0.247] | 0.96 | 0.73 |

## preparing_lunch_box: 19 scenes with 3 attempts; left out (fewer attempts): {303: 2}
- scenes where all attempts have equal true q: 2 of 19
- Random 0.272 [0.205, 0.336]; Perfect 0.430 [0.342, 0.509]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.319 | [0.222, 0.415] | +0.047 | [+0.006, +0.091] | 0.65 | 0.38 |
| q_amended_prereg__vis | 0.319 | [0.228, 0.412] | +0.047 | [+0.006, +0.091] | 0.65 | 0.38 |
| q_endonly_lastvis__vis | 0.310 | [0.216, 0.404] | +0.038 | [-0.015, +0.099] | 0.61 | 0.08 |
| q_amended_lastvis__vis | 0.310 | [0.219, 0.406] | +0.038 | [-0.015, +0.102] | 0.61 | 0.15 |
| q_endonly_proposed__vis | 0.310 | [0.219, 0.404] | +0.038 | [-0.015, +0.099] | 0.61 | 0.08 |
| q_amended_proposed__vis | 0.310 | [0.219, 0.404] | +0.038 | [-0.015, +0.099] | 0.61 | 0.15 |
| q_endonly_prereg__geom | 0.308 | [0.225, 0.392] | +0.037 | [+0.012, +0.064] | 0.62 | 0.46 |
| q_amended_prereg__geom | 0.308 | [0.225, 0.390] | +0.037 | [+0.012, +0.064] | 0.62 | 0.46 |
| q_endonly_lastvis__geom | 0.420 | [0.332, 0.500] | +0.148 | [+0.099, +0.199] | 0.94 | 0.93 |
| q_amended_lastvis__geom | 0.425 | [0.342, 0.504] | +0.154 | [+0.108, +0.202] | 0.97 | 0.96 |
| q_endonly_proposed__geom | 0.420 | [0.333, 0.500] | +0.148 | [+0.099, +0.200] | 0.94 | 0.93 |
| q_amended_proposed__geom | 0.425 | [0.342, 0.504] | +0.154 | [+0.110, +0.202] | 0.97 | 0.96 |

## turning_on_radio: 20 scenes with 3 attempts
- scenes where all attempts have equal true q: 10 of 20
- Random 0.300 [0.167, 0.450]; Perfect 0.550 [0.350, 0.750]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_endonly_prereg__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__vis | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__vis | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_prereg__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_prereg__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_lastvis__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_lastvis__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_endonly_proposed__geom | 0.300 | [0.167, 0.450] | +0.000 | [+0.000, +0.000] | 0.75 | nan |
| q_amended_proposed__geom | 0.300 | [0.167, 0.433] | +0.000 | [+0.000, +0.000] | 0.75 | nan |

