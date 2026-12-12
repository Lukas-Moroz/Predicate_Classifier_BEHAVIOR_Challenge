# Threshold rule V2 (written 2026-12-01 BEFORE any rollout was re-scored with it)

Data: v3_joint LOTO out-of-fold logits of the selected config (A_mlp256_do0.5_wd0.01_ep20) on `pred_index.usable` rows
(non-held-out tasks, train/val splits, label>=0, no near_occluder/not_visible). No held-out task, no rollout data.

Rule, per predicate:
1. Candidate thresholds = all unique OOF logits of that predicate.
2. Per candidate compute the MACRO balanced accuracy = mean over LOTO folds (tasks) of the fold's balanced accuracy
   (folds with one class are skipped), so a large task cannot dominate.
3. Class-prior constraint: the pooled predicted-positive rate must lie in [0.5 x prior, 2 x prior], prior = pooled positive rate.
4. Threshold = argmax macro-BA among feasible candidates (lowest wins ties). If none feasible, the (1 - prior) quantile of the pooled logits.
Old thresholds (pooled-OOF argmax BA, `selection.json`) stay reported next to the new ones. Old scoring output is unchanged (new rule = opt-in `--threshold-rule v2`).
