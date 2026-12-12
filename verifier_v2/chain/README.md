# verifier_v2 chain: 3 pre-queued GPU jobs, each reviewed by headless Claude

```
round 1 (GPU): extract features + train + evaluate ──► claude -p review ──► SOLID / REVISE / FAILED
round 2 (GPU, afterany r1): runs only if r1 = REVISE; runs what the review asked (default: train on cached features) ──► review
round 3 (GPU, afterany r2): runs only if r2 = REVISE ──► final review (SOLID / NEEDS_HUMAN / FAILED)
```
A round whose predecessor was not REVISE exits within seconds, so the queued GPU slot is released almost immediately.

## Submit (from a KOA login shell)
```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/chain
bash submit_chain.sh          # or: bash submit_chain.sh --print   (show the sbatch commands only)
squeue -u $USER -n verifier-v2-chain
cat STATUS.md                 # one line per finished round
```
Per round: `logs/chain-<job>.log`, run outputs in `../model/runs/chain_r<N>_<job>/`, review in
`.../review/{REVIEW.md,VERDICT.json,code.diff,claude_output.json}`, state in `state/round_<N>.json`.

## What the reviewer may and may not do
`DECISION_RULES.md` (written before any results) is appended to its system prompt.
- It may edit only `../model/*.py` and `../model/config.json`.
- It may tune head hyperparameters on **validation only**.
- It may re-train heads inside the job (`rerun_train.sh`, max 6 times).
- It never touches the data, the labels, the splits or the encoder.
- It never tunes on test or held-out results, never deletes, and never submits jobs.
- It has no network access besides the Claude API.

Tool access is enforced by `--allowedTools` / `--disallowedTools`. The working directory is `model/`.

## Auth
- **Default:** your normal Claude Code login (`~/.claude`), shared through your NFS home. The reviewer is isolated
  from your plugins, MCP connectors and skills (`--setting-sources project --strict-mcp-config
  --disable-slash-commands`).
- **Optional:** put `export ANTHROPIC_API_KEY=...` in `~/.config/verifier_chain/auth.env` with `chmod 600`. The
  reviewer then runs with `--bare`. Never put keys in these scripts.
- If the GPU node cannot reach api.anthropic.com, the review is skipped, the round is recorded as NO_REVIEW, and the
  chain stops.

## Knobs (export before `submit_chain.sh`; sbatch passes the environment)
`MAX_ROUNDS` (3), `REVIEW_TIMEOUT` (45m), `REVIEW_MODEL` (opus), `REVIEW_EFFORT` (high), `ROUND1_MODE` (all),
`CHAIN_SAMPLES` (default `../train_sets/open_hard/samples.parquet`: the OPEN data with the 591 near-threshold rows
given their simulator label instead of −1, per the user's 2026-11-30 decision. The original is `../data/samples.parquet`.
A stray `SAMPLES` in your shell is ignored.) Evaluation reports these rows as the slice `hard_near_threshold`.

Reviewer dry run on the CPU dev run (2026-11-30): it ran headless with your login, isolated. It took 2.8 min,
33 turns and about $1.25 of usage. Its verdict was correct, the tool limits held, and VERDICT.json was valid.

## Known limits
- The review runs inside the GPU allocation (≤ 45 min of the GPU sitting mostly idle). The user chose this.
- `kill-shared` jobs can be preempted. `--requeue` restarts the round. Feature extraction resumes from chunks, but a
  review interrupted mid-edit could leave partial code edits (recorded in `review/code.diff` of the restarted round).
- The repository `CLAUDE.md` still describes Claude as audit-only. The reviewer is told that this folder is
  explicitly authorized. Update `CLAUDE.md` yourself if you want that to be permanent.
- Rate limits: if your Claude plan is rate-limited when the review runs, the review may fail. The round then becomes
  NO_REVIEW and the chain stops safely.
