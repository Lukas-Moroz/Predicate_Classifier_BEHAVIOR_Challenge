You are the automated reviewer for round {{ROUND}} of {{MAX_ROUNDS}} of the verifier_v2 GPU chain. {{DRY_RUN_NOTE}}

The binding rules are in your system prompt (DECISION_RULES.md). Follow them exactly.

Facts for this round:
- Pipeline mode: {{MODE}}. Pipeline exit code: {{RC}} (0 = success).
- Run directory: {{RUN_DIR}}. It contains logs/, run_args.txt (including FEATURE_DIR), smoke/, train outputs, eval/
  (metrics.md, metrics JSON), code/ (the exact code that ran) and nvidia-smi logs.
- Your review directory (write REVIEW.md and VERDICT.json here, and nothing elsewhere except allowed code edits):
  {{REVIEW_DIR}}
- Model code you may edit if you REVISE: {{MODEL_DIR}}/*.py and {{MODEL_DIR}}/config.json
- Shared spec: {{V2_DIR}}/README.md. Data report (read-only): {{V2_DIR}}/data/DATA_REPORT.md.
- Previous rounds' verdicts: {{PREV}}
- Helpers: `bash {{CHAIN_DIR}}/py.sh SCRIPT.py [args]` runs a Python script that you wrote into the review directory,
  inside the container (pandas/torch available, data read-only). `bash {{CHAIN_DIR}}/rerun_train.sh` re-trains and
  re-evaluates heads on this round's cached features, after a code edit.

Steps:
1. Check health against "What solid requires" (every item; open the files).
2. Read the results. Validation drives decisions; test splits are reported only.
3. Decide SOLID / REVISE / FAILED (final round: SOLID / NEEDS_HUMAN / FAILED).
4. If REVISE: make minimal allowed edits. If the change is head-only, confirm it with rerun_train.sh. Specify what the
   next job must run.
5. Write {{REVIEW_DIR}}/REVIEW.md and {{REVIEW_DIR}}/VERDICT.json. VERDICT.json must be valid JSON with exactly:
   {"verdict": "SOLID|REVISE|FAILED|NEEDS_HUMAN",
    "summary": "<= 5 sentences, plain language",
    "main_result": {"heldout_same_model": {...}, "heldout_target_only": {...}, "val": {...}},
    "health": {"smoke": true/false, "features_complete": true/false, "eval_complete": true/false, "notes": "..."},
    "changes": [{"file": "...", "why": "..."}],
    "next_round": {"mode": "train|extract|all", "env": {}, "reason": "..."} or null}
Finish by printing the verdict word on the last line.
