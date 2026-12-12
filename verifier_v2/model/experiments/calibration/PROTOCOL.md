# Per-episode relative calibration: PROTOCOL (written 2026-12-01 before any calibration result was computed)

Motivation (RESUME.md, "D follow-up: THRESHOLD TRANSFER"): within a task the frozen-SigLIP head ranks frames reasonably
(AUROC), but the logit offset shifts by task / scene / crop type, so one global threshold does not transfer
(detector-crop OPEN threshold -5.6 -> +2.2; rollout radio threshold in the tail). Question: does a runtime-legal,
per-episode relative calibration of the SAME logits improve leave-one-task-out (LOTO) balanced accuracy?

## Data (no new fits, no new features, CPU only)
- Oracle crops: v3_joint OOF logits of the selected config `A_mlp256_do0.5_wd0.01_ep20` (oof_preds/, pred_index.parquet).
- Detector crops: grounding/loto_detector/oof_det/ (same config, same folds, same pred_index rows; asserted there).
- Rows: pred_index rows = train/val rows of non-held-out tasks. Held-out tasks (test_heldout_task) are never read.
- Scored rows: `usable` (label >= 0, no excluded flags), label = pred_index.label (as v3_joint).
- Sequence = (source, task_id, episode_id, args, predicate), ordered by frame. Calibration statistics use ALL pred_index
  rows of the sequence (also -1 / not_visible / flagged rows) because visibility and flags are privileged; at runtime
  the verifier would score every frame it gets.

## Candidate calibrations (all causal: the value at frame t uses only the model's own logits at frames <= t)
- (a) global: s_t (no calibration). Threshold rule = nested LOTO (see Selection). Reference rows also reported:
  the v3_joint pooled-OOF threshold and the thr_v2 rule thresholds (THRESHOLD_RULE_V2.md), both as published.
- (b) start offset: s_t - median(s over the first min(n_t, K) frames of the sequence), K in {1, 3, 5, 10, 20}
  (n_t = frames seen up to t). Assumption: the object's state over the first K sampled frames is the predicate's
  "start" state (normally false: closed / not inside / off). Checked and reported per predicate: the fraction of
  sequences whose first-K truth is all 0, and whether the first sampled frame is near the episode start (pool
  sampling is not uniform: some builders sample around state flips).
- (c1) causal z-score: (s_t - mean(s_<=t)) / max(std(s_<=t), 0.5), the floor avoids blow-up at the start.
- (c2) causal rank: fraction of frames <= t with s < s_t (in [0,1]).
- (d) running-min offset: s_t - min(s_<=t). Justification: assumes only that the predicate was false at SOME earlier
  frame (weaker than (b)); the most negative score so far is the "false" anchor.
- (e) start offset with fallback: (b) with K=5, plus the global logit, averaged: 0.5*s_t + 0.5*(b). Hedge between
  absolute evidence and relative evidence (fixed weight 0.5, not tuned).

## Selection and reporting (pool only, LOTO)
- For every method (and K), the threshold for left-out task T is chosen on the other tasks' usable rows of the same
  predicate by argmax of mean per-task balanced accuracy (macro-BA, as thr_v2, without the prior constraint). The
  constraint is reported as a sensitivity row only.
- Per predicate, per method: mean LOTO fold balanced accuracy (nested threshold), mean fold AUROC (per task), pooled
  AUROC over all tasks (cross-task calibration shows up here), per task table.
- Selection of method (and K) per predicate is NESTED: for each left-out task, the (method, K) with the best mean
  fold BA on the other tasks is chosen and applied; that nested score is the headline "calibration" number.
- Baselines: elapsed-time (normalised) LOTO from v3_joint selection.json (same rows), and (a).
- A calibration "helps" only if its nested score beats (a) by >= 0.02 mean fold BA and is ahead in a majority of
  folds; otherwise reported as no improvement. Small folds (3-6 per predicate) => exploratory, one seed.
- Detector crops: identical procedure, run separately (no reuse of oracle choices).

## Rollouts (exploratory check, frozen)
- The method/K chosen on the FULL oracle pool (non-nested, all folds) and its full-pool threshold are applied
  unchanged to rollout_eval/scores/oracle_v1_v3joint_real_thrv2/per_frame.parquet logits (sequence = episode x atom,
  ordered by step, all frames). Reported: false-alarm rate on visible truth-0 frames per group (radio / trash / fridge)
  vs the thr_v2 global threshold, and how many radio positive frames are called positive. No retuning on rollouts.
  Note: rollout frames are uniform from episode start, unlike pool sampling.
