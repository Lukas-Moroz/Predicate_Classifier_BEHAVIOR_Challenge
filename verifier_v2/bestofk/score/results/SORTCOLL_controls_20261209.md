# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/sortcoll_controls_optall)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## collecting_childrens_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 1 of 10
- Random 0.486 [0.338, 0.610]; Perfect 0.643 [0.457, 0.786]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg__vis | 0.498 | [0.336, 0.660] | +0.012 | [-0.062, +0.086] | 0.53 | -0.12 |
| q_endonly_prereg__vis | 0.498 | [0.338, 0.660] | +0.012 | [-0.062, +0.083] | 0.53 | -0.12 |
| q_amended_lastvis__vis | 0.560 | [0.402, 0.686] | +0.074 | [+0.019, +0.136] | 0.62 | 0.77 |
| q_endonly_lastvis__vis | 0.560 | [0.400, 0.683] | +0.074 | [+0.019, +0.138] | 0.62 | 0.77 |
| q_amended_proposed__vis | 0.560 | [0.405, 0.686] | +0.074 | [+0.019, +0.136] | 0.62 | 0.77 |
| q_endonly_proposed__vis | 0.560 | [0.400, 0.686] | +0.074 | [+0.019, +0.136] | 0.62 | 0.77 |
| q_amended_prereg__geom | 0.514 | [0.348, 0.676] | +0.029 | [-0.000, +0.076] | 0.53 | 0.16 |
| q_endonly_prereg__geom | 0.514 | [0.343, 0.671] | +0.029 | [-0.000, +0.076] | 0.53 | 0.16 |
| q_amended_lastvis__geom | 0.631 | [0.445, 0.786] | +0.145 | [+0.086, +0.202] | 0.92 | 0.97 |
| q_endonly_lastvis__geom | 0.631 | [0.443, 0.786] | +0.145 | [+0.086, +0.202] | 0.92 | 0.97 |
| q_amended_proposed__geom | 0.631 | [0.445, 0.786] | +0.145 | [+0.086, +0.205] | 0.92 | 0.97 |
| q_endonly_proposed__geom | 0.631 | [0.440, 0.788] | +0.145 | [+0.086, +0.205] | 0.92 | 0.97 |

## sorting_vegetables: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 1 of 10
- Random 0.190 [0.121, 0.262]; Perfect 0.315 [0.208, 0.415]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg__vis | 0.173 | [0.054, 0.312] | -0.017 | [-0.097, +0.086] | 0.45 | -0.12 |
| q_endonly_prereg__vis | 0.173 | [0.058, 0.315] | -0.017 | [-0.100, +0.083] | 0.45 | -0.12 |
| q_amended_lastvis__vis | 0.223 | [0.121, 0.337] | +0.033 | [-0.018, +0.114] | 0.53 | 0.43 |
| q_endonly_lastvis__vis | 0.223 | [0.122, 0.335] | +0.033 | [-0.021, +0.113] | 0.53 | 0.43 |
| q_amended_proposed__vis | 0.223 | [0.123, 0.336] | +0.033 | [-0.021, +0.114] | 0.53 | 0.43 |
| q_endonly_proposed__vis | 0.223 | [0.124, 0.340] | +0.033 | [-0.018, +0.113] | 0.53 | 0.43 |
| q_amended_prereg__geom | 0.232 | [0.117, 0.355] | +0.042 | [-0.040, +0.136] | 0.62 | 0.59 |
| q_endonly_prereg__geom | 0.232 | [0.115, 0.358] | +0.042 | [-0.041, +0.137] | 0.62 | 0.59 |
| q_amended_lastvis__geom | 0.312 | [0.204, 0.415] | +0.122 | [+0.063, +0.191] | 0.95 | 0.84 |
| q_endonly_lastvis__geom | 0.312 | [0.208, 0.415] | +0.122 | [+0.063, +0.190] | 0.95 | 0.84 |
| q_amended_proposed__geom | 0.312 | [0.204, 0.415] | +0.122 | [+0.063, +0.191] | 0.95 | 0.84 |
| q_endonly_proposed__geom | 0.312 | [0.200, 0.415] | +0.122 | [+0.062, +0.188] | 0.95 | 0.84 |

