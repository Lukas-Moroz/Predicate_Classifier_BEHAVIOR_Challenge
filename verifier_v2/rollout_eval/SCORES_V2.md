# SCORES_V2: rollout scoring with non-held-out-derived thresholds (EXPLORATORY)

Written 2026-12-01. No predicate is visually verified (v3_joint selection.json), so everything here is exploratory. Head, features, table unchanged
(`heads/v3joint_A_mlp256…_pool.pt`, `features/54bc17a9ead7590a_vis`, `tables/oracle_v1`); v3_joint and held-out data untouched. Old output kept at
`scores/oracle_v1_v3joint_real/`; new at `scores/oracle_v1_v3joint_real_thrv2/` (`score_rollouts.py --threshold-rule v2`, default still v1). Rule fixed in
`THRESHOLD_RULE_V2.md` before re-scoring; code `thr_v2.py`. No job submitted.

## Thresholds (logit), from the LOTO OOF pool of non-held-out tasks only
| predicate | old (pooled-OOF argmax BA) | new (constrained macro-BA) | pool prior | pred-pos rate on pool old -> new | macro-BA on pool old -> new |
|---|---|---|---|---|---|
| inside | -0.430 | -0.060 | 0.180 | 0.294 -> 0.279 | 0.687 -> 0.687 |
| open | -5.617 | -4.388 | 0.347 | 0.485 -> 0.420 | 0.713 -> 0.715 |
| toggled_on | -11.835 | -6.226 | 0.137 | 0.629 -> 0.233 | 0.661 -> 0.602 |

Rule: argmax over thresholds of the mean per-task balanced accuracy, subject to predicted-positive rate in [0.5, 2] x pool prior. Old toggled_on already predicted
"on" for 63% of the pool (prior 14%), so "degenerate" is a pool property, not only a rollout one. The constraint costs 0.06 pool macro-BA there.

## Tables (new thresholds unless "old")
| group | atom-episodes | vis neg frames | FPR old | FPR new | FP frames old->new | longest FP run old->new (frames) | latch 3:0.5 FP-rate old->new | latch false completion old->new |
|---|---|---|---|---|---|---|---|---|
| radio (all-negative episodes only) | 2 | 2025 | 0.999 | 0.630 | 2022->1275 | 1001->310 | 0.943->0.541 | 2/2->2/2 |
| radio (episodes with a positive frame) | 5 | 2109 | 0.976 | 0.635 | 2058->1339 | 546->277 | 0.865->0.543 | 0/5->0/5 |
| trash  | 3 | 6239 | 0.082 | 0.032 | 514->200 | 17->8 | 0.042->0.013 | 2/3->2/3 |
| fridge  | 1 | 195 | 0.226 | 0.159 | 44->31 | 12->10 | 0.027->0.025 | 1/1->1/1 |
| tupperware-fridge  | 2 | 752 | 0.000 | 0.000 | 0->0 | 0->0 | 0.000->0.000 | 0/2->0/2 |

Radio per episode (success episodes have 1 positive frame = terminating step)

| episode | success | FPR old | FPR new | TPR new (1 frame) | pos-frame frac of negatives above | state before flip (new) | latch first-on step (new) / flip step |
|---|---|---|---|---|---|---|---|
| sel1/305 | 0.0 | 1.000 | 0.668 | nan | n/a | - | 360 / - |
| sel1/306 | 1.0 | 0.979 | 0.578 | 1 | 0.49 | 1 | 429 / 1445 |
| sel1/308 | 1.0 | 1.000 | 0.675 | 1 | 0.21 | 1 | 156 / 1157 |
| sel1/310 | 1.0 | 0.997 | 0.725 | 1 | 0.04 | 1 | 150 / 1171 |
| sel2/306 | 1.0 | 0.905 | 0.407 | 0 | 0.81 | 0 | 441 / 1641 |
| sel2/308 | 1.0 | 0.998 | 0.760 | 1 | 0.46 | 0 | 147 / 1870 |
| sel2/310 | 0.0 | 0.997 | 0.595 | nan | n/a | - | 168 / - |

Detection delay (new thresholds), all truth transitions that exist

| episode | atom | transition | per-frame | latch 3:0.5 |
|---|---|---|---|---|
| sel1/306 | radio_89 | on | 0 steps (already on before: not a detection) | MISSED |
| sel1/308 | radio_89 | on | 0 steps (already on before: not a detection) | 0 steps (already on before: not a detection) |
| sel1/310 | radio_89 | on | 0 steps (already on before: not a detection) | 0 steps (already on before: not a detection) |
| sel2/306 | radio_89 | on | MISSED | MISSED |
| sel2/308 | radio_89 | on | 0 steps | 0 steps (already on before: not a detection) |

## Verified (computed from logged data and the scripts above)
- The old -11.8 threshold called 90-100% of visible radio frames per episode "on" (97.6-99.9% pooled); the new one still calls 41-76%. Radio false-alarm rate is lower but remains very high in
  both all-negative episodes (63%) and the others (64%).
- Trash `inside` FPR falls 8.2% -> 3.2%, fridge `open` 22.6% -> 15.9%; both still have false completions in the latch (trash 2/3 atoms, fridge 1/1) and neither
  episode contains a positive, so true-positive behaviour is untested there.
- Radio positives: 5 frames in total (one per successful episode; sel2/306 missed at the per-frame level). The 1-frame stretch makes delay uninformative: in 3 of 5 episodes the
  state was already "on" before the flip. The only genuine per-frame detection is sel2/308 (state before = off), and that positive frame ranks 0.46 of negatives above it.
- Radio AUROC (0.19-0.96, 5 frames) is threshold-free and unchanged by this work: 0.565 pooled.

## Interpretation (not verified)
- The new rule fixes the threshold degeneracy only partly; the radio head's ranking is near chance (pooled AUROC 0.565), so no threshold can fix it. Consistent with toggled_on LOTO bAcc .661 < elapsed-time .768.
- Latch first-on steps (150-441) precede the flip (1157-1870) by 1000+ steps in every episode: the latch fires on false alarms, not on the button press.
- Domain shift (JPEG vs mp4) and crop framing could contribute; not isolated here.

## Limits
Thresholds are pool-derived, not rollout-tuned, but the rule was chosen after seeing that the old one failed on rollouts. Radio has 5 positives; no inside positive exists in the trash rollout.
Latch k/delta untuned for toggled_on/open. Reproduce: `bash pyrun.sh score_rollouts.py --table tables/oracle_v1 --features features/54bc17a9ead7590a_vis --head heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt --threshold-rule v2 --out scores/<new_dir>; python3 report_v2.py`.
