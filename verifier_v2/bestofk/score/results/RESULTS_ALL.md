# Best-of-K: results on ALL episodes (2026-12-07 ~19:50 UTC)
Data: tables batch1_20261207 + batch2_20261207 = every finished rollout (lunch 60, toys 30, trash 60+, radio 64);
K = 3, first 3 attempts per scene by start time. Arms and CIs: bok_analysis.py (10,000 bootstrap resamples over
scenes, seed 0). Files: ALL_so400m.md (primary encoder), ALL_base.md (secondary), ALL_controls.md (no classifier).
The frame rule is NOT yet decided by the user: "pre-registered" = last 10 frames, unseen = not satisfied;
"proposed" = last 10 visible frames OR the final frame (DESIGN.md 2026-12-07 ~12:30). Both reported.

| task (scenes) | Random | Perfect | so400m pre-registered | so400m proposed | base proposed | geometry control, proposed |
|---|---|---|---|---|---|---|
| lunch (20) | 0.269 | 0.425 | 0.317 (+0.047 [+0.022, +0.075]) | 0.361 (+0.092 [+0.033, +0.156]) | 0.374 (+0.104) | 0.421 (+0.151) |
| toys (10) | 0.256 | 0.467 | 0.339 (+0.083 [+0.011, +0.161]) | 0.450 (+0.194 [+0.094, +0.306]) | 0.433 (+0.178) | 0.450 (+0.194) |
| trash (20) | 0.161 | 0.333 | 0.317 (+0.156 [+0.078, +0.239]) | 0.333 (+0.172 [+0.094, +0.256]) | 0.303 (+0.142) | 0.319 (+0.158) |
| radio (20) | 0.300 | 0.550 | 0.300 (+0) | 0.300 (+0) | 0.300 (+0) | n/a |

Verified: every Classifier - Random CI for the inside tasks excludes 0 under both frame rules with so400m.
Radio: the classifier cannot tell this radio on from off (final-frame logits on vs off nearly equal); null by failure.
Interpretation (not verified further): with simulator-pose crops a no-image geometry heuristic matches or beats the
classifier on every inside task, so these results show the classifier ranks attempts well under oracle
localization, not that it would without simulator poses.
