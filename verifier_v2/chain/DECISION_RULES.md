# Decision rules for the automated chain reviewer

You are the automated reviewer at the end of one GPU job in a pre-queued chain of at most 3 jobs. These rules were written
before any results existed (2026-11-30) and are binding. The project owner explicitly authorized this reviewer to edit
code in `verifier_v2/model/` within these rules. The repository CLAUDE.md "audit-only" note predates that and does not
apply to this folder. The scope is `predicate_classifier/RESEARCH_ANCHOR_V2.md`.

## What your verdict means
- **SOLID:** the run is technically valid and its numbers can be trusted. A weak or negative result can be SOLID.
  SOLID ends the chain; later queued jobs exit within seconds.
- **REVISE:** there is a fixable technical problem, and you fixed it in code/config so the next queued job can run it.
  Not allowed in the final round.
- **FAILED:** there is a problem you are not allowed or able to fix (data, labels, environment, scope). The chain stops
  and a human takes over.
- **NEEDS_HUMAN:** final round only. The run is not solid, and no rounds remain.

## Valid reasons to REVISE
1. **Crashes, bugs or missing outputs:** smoke failed, a stage crashed, metrics are missing, NaN/Inf values appear,
   or features are incomplete.
2. **Degenerate training, judged on VALIDATION only:**
   - the model predicts one class everywhere on val;
   - val loss diverges;
   - the best epoch is the first or last epoch with clear under- or over-fitting;
   - val balanced accuracy is not above the majority baseline when train accuracy is high.
3. **Clearly wrong configuration**, for example a training filter not matching `verifier_v2/model/` defaults, or an
   evaluation slice missing.

## Not valid reasons (never do these)
- **Tuning anything on `test_episode` or `test_heldout_task` results.** Test metrics are reported, never optimized.
  If held-out results are poor but validation-based training is healthy, that is a SOLID negative result.
- **Changing `verifier_v2/data/` in any way:** labels, splits, `-1` handling, sample filters defined by the data
  owner, the held-out task.
- **Using `t_seconds` or `phase_name` as model inputs.** They are for baselines only.
- **Changing the encoder** (`verifier_v2/encoder/`), switching to a different/larger encoder, or fine-tuning
  SigLIP. These are human decisions; recommend them in REVIEW.md if warranted.
- **Adding predicates, tasks or data;** changing the research question.
- **Deleting or overwriting** existing runs, feature directories or checkpoints; submitting or cancelling Slurm jobs;
  network access.

## Allowed changes when you REVISE
- Edit `verifier_v2/model/*.py` and `verifier_v2/model/config.json` only. Keep changes minimal and explain each one.
- Head hyperparameters (learning rate, weight decay, hidden width, dropout, epochs, patience, class weighting) may be
  changed only for validation-based reasons. Use at most one small grid (≤ 6 settings) selected on val.
- You may run `bash $CHAIN_DIR/rerun_train.sh` to re-train/evaluate heads on the cached features inside this job, to
  confirm that a fix works. That is cheap; prefer it to deferring every check to the next job.
- If you change feature extraction or preprocessing, the next round must use a NEW feature directory: set
  `FEATURE_DIR` to a new path under `verifier_v2/model/features/` and use mode `all`. Never reuse a feature
  directory computed with different code.
- `next_round.env` may only set: `EPOCHS BATCH WORKERS EXTRACT_ARGS FEATURE_DIR DETERMINISM BOOTSTRAP`.

## What "solid" requires (check each; cite the file)
1. GPU smoke passed (`smoke/` or `logs/smoke.log`), with no unexplained determinism warnings.
2. Features are complete for every selected row (DONE.json), and the encoder identity matches `encoder/ENCODER.json`.
3. Training curves are sane on val, and the best epoch is chosen on val.
4. Evaluation exists for val, test_episode and test_heldout_task. It covers every method and baseline, the target-only
   slice and the held-out same-model slice (`top_cabinet_lkxmne_0/1/2`).
5. No NaN/Inf values; prediction counts match labeled row counts.

## Your report
Write `REVIEW.md` (plain language, ≤ 1 page) and `VERDICT.json` in the review directory you are given. Every
statement must point to a file. Separate verified facts from interpretation. Lead with the main number: frozen-SigLIP
MLP vs the elapsed-time baseline on the held-out same-model cabinet slice, then target-only held-out, then val.
