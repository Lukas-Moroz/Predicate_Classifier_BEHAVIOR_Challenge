# Best-of-K results (/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/sortcoll_base_optall)

K = 3; attempts = first 3 episodes per scene by start time. True q = evaluator q_score.final.

## collecting_childrens_toys: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 1 of 10
- Random 0.486 [0.338, 0.610]; Perfect 0.643 [0.457, 0.786]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.529 | [0.367, 0.681] | +0.043 | [-0.000, +0.095] | 0.60 | 0.07 |
| q_endonly_prereg | 0.529 | [0.371, 0.681] | +0.043 | [-0.000, +0.095] | 0.60 | 0.07 |
| q_amended_lastvis | 0.576 | [0.405, 0.733] | +0.090 | [+0.019, +0.167] | 0.53 | 0.58 |
| q_endonly_lastvis | 0.576 | [0.405, 0.733] | +0.090 | [+0.019, +0.167] | 0.53 | 0.58 |
| q_amended_proposed | 0.576 | [0.410, 0.733] | +0.090 | [+0.019, +0.167] | 0.53 | 0.58 |
| q_endonly_proposed | 0.576 | [0.405, 0.733] | +0.090 | [+0.019, +0.167] | 0.53 | 0.58 |

## sorting_vegetables: 10 scenes with 3 attempts
- scenes where all attempts have equal true q: 1 of 10
- Random 0.190 [0.121, 0.259]; Perfect 0.315 [0.208, 0.415]

| estimated-q variant | Classifier | 95% CI | Classifier - Random | 95% CI | picks a max-q attempt | Spearman(est, true) |
|---|---|---|---|---|---|---|
| q_amended_prereg | 0.238 | [0.123, 0.362] | +0.049 | [-0.033, +0.141] | 0.70 | 0.51 |
| q_endonly_prereg | 0.238 | [0.123, 0.362] | +0.049 | [-0.036, +0.144] | 0.70 | 0.52 |
| q_amended_lastvis | 0.312 | [0.204, 0.415] | +0.122 | [+0.064, +0.188] | 0.95 | 0.75 |
| q_endonly_lastvis | 0.312 | [0.204, 0.415] | +0.122 | [+0.065, +0.191] | 0.95 | 0.75 |
| q_amended_proposed | 0.312 | [0.204, 0.415] | +0.122 | [+0.067, +0.187] | 0.95 | 0.75 |
| q_endonly_proposed | 0.312 | [0.208, 0.415] | +0.122 | [+0.065, +0.190] | 0.95 | 0.75 |

