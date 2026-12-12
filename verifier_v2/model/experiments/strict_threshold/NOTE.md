# strict_threshold: NOTE (written 2026-12-01 before computing any strict number)

This is a SENSITIVITY REANALYSIS of existing LOTO out-of-fold (OOF) outputs, not a new pre-registered experiment.
No fits, no new features, no held-out data (asserted: pred_index has no test_heldout_task rows).

Why: the pre-registered selection (PROTOCOL_V3 / v3_joint loto_v3.cmd_select, reused by spatial_loto) scores every LOTO
fold at ONE pooled-OOF threshold per predicate = argmax balanced accuracy over all folds' OOF logits, i.e. the left-out
task's own scores help choose its threshold (optimistic; see RESUME.md CALIBRATION entry).

Strict variant (only change): for each left-out task T, the threshold is common.best_threshold on the OTHER tasks'
usable rows of the same predicate (same rule as the pooled version), then applied to T. The elapsed-time baseline is
re-scored the same way (its OOF scores rebuilt exactly as loto_v3.loto_baselines does: evaluate.fit_binned on t_norm,
fit on other tasks' target rows). Verdict rule unchanged: gap >= 0.05 and model ahead in >= ceil(0.8 x folds).

Models (selected configs, unchanged): v3_joint A_mlp256_do0.5_wd0.01_ep20; spatial base S4_mlp256_do0.5_wd0.01_ep20;
spatial so400m GC_mlp64_do0.5_wd0.01_ep20 (M2 selection). Sanity: pooled numbers must reproduce the published ones.
Config selection itself is NOT redone under the strict threshold (reported as a limitation).
