# Stage 0 audit: supporting scripts and evidence (Claude Code, 2026-11-30)

Deliverables are one level up: `ORACLE_SWITCH_AUDIT.md`, `PHASE_PREDICATE_MAPPING.{csv,md}`, `STAGE0_DATA_AVAILABILITY.md`.
The four earlier documents in `research_gap_audit/` (2026-11-29) are unchanged.

Every script here is read-only and CPU-only. None launches OmniGibson or uses the network. Each refuses to overwrite its outputs without `--force` / `FORCE=1`.

| Script | Output (`evidence/`) | Purpose |
|---|---|---|
| `scripts/collect_ws1_evidence.sh` | `ws1_source_excerpts.txt`, `ws1_blob_ids.txt` | Line-numbered excerpts of every cited source, taken from pinned remote-branch commits, plus absence checks |
| `scripts/phase_predicate_mapping.py` | `phase_mapping_auto.csv`, `phase_mapping_task_stats.json`, `phase_mapping_inputs.sha256` | Planner phases × annotations × BDDL scope and goals; ordering support across 200 demos |
| `scripts/phase_predicate_annotate.py` | `../../PHASE_PREDICATE_MAPPING.csv` | Rule table plus explicit per-phase overrides (each with a reason) |
| `scripts/ordering_variants.py` | `ordering_variants.json` | How demos deviate from the plan, with navigation excluded |
| `scripts/restate_phase_done_counts.py` | `phase_done_restated.json` | Arithmetic check of the published 73 % / 34 % counts (not a reproduction) |

Pinned refs:
- `origin/challenge/pi05-baseline` = `f93a3459e`
- `origin/feat/47-phase-detector` = `c90176688`
- `origin/feat/phase-done-detector` = `f15b93a9e`

Run with the host `python3`. Only the standard library is needed.
