# ontop_loto arm J: pre-registered slices (selected `A_mlp256_do0.5_wd0.01_ep20`, thresholds fixed)

| predicate | fold | note | slice | n | pos | bal. acc | AUROC |
|---|---|---|---|---|---|---|---|
| ontop | task67 | clean-truth test (plates/sink) | usable_primary | 5446 | 1101 | 0.495 | 0.370 |
| ontop | task67 | clean-truth test (plates/sink) | stable_truth | 5263 | 1009 | 0.495 | 0.358 |
| ontop | task67 | clean-truth test (plates/sink) | conflicting_referent | 452 | 226 | 0.518 | 0.618 |
| ontop | task67 | clean-truth test (plates/sink) | not_visible | 367 | 337 | 0.406 | 0.076 |
| ontop | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | usable_primary | 12256 | 6101 | 0.497 | 0.486 |
| ontop | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | stable_truth | 5757 | 2840 | 0.497 | 0.500 |
| ontop | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | not_visible | 2014 | 1240 | 0.728 | 0.821 |
| nextto | task67 | clean-truth test (plates/sink) | usable_primary | 5029 | 1737 | 0.510 | 0.522 |
| nextto | task67 | clean-truth test (plates/sink) | stable_truth | 3796 | 1228 | 0.500 | 0.522 |
| nextto | task67 | clean-truth test (plates/sink) | conflicting_referent | 1124 | 562 | 0.503 | 0.523 |
| nextto | task67 | clean-truth test (plates/sink) | not_visible | 367 | 203 | 0.450 | 0.474 |
| nextto | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | usable_primary | 12256 | 11541 | 0.469 | 0.383 |
| nextto | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | stable_truth | 12220 | 11511 | 0.468 | 0.380 |
| nextto | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | not_visible | 2014 | 1273 | 0.528 | 0.613 |
| touching | task67 | clean-truth test (plates/sink) | usable_primary | 5395 | 1240 | 0.495 | 0.388 |
| touching | task67 | clean-truth test (plates/sink) | stable_truth | 5192 | 1138 | 0.495 | 0.380 |
| touching | task67 | clean-truth test (plates/sink) | conflicting_referent | 504 | 252 | 0.512 | 0.602 |
| touching | task67 | clean-truth test (plates/sink) | not_visible | 367 | 337 | 0.439 | 0.063 |
| touching | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | usable_primary | 12256 | 6101 | 0.498 | 0.481 |
| touching | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | stable_truth | 5757 | 2840 | 0.501 | 0.489 |
| touching | task70 | UNSTABLE-truth test (chicken/plate, ontop flickers while carried) | not_visible | 2014 | 1240 | 0.749 | 0.812 |

## Interference check vs v3_joint (mean fold bal. acc / AUROC)

| predicate | v3 | J | per-fold delta |
|---|---|---|---|
| inside | 0.687 / 0.672 | 0.703 / 0.757 | 50: -0.007, 54: +0.017, 62: +0.126, 67: -0.024, 70: -0.007, 91: -0.008 |
| open | 0.713 / 0.820 | 0.703 / 0.816 | 2: +0.015, 8: +0.016, 25: -0.040, 67: -0.032, 70: -0.012 |
| toggled_on | 0.661 / 0.807 | 0.584 / 0.750 | 0: -0.012, 70: -0.206, 77: -0.014 |
