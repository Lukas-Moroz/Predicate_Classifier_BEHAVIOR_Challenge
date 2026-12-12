# grasp_mechanics_audit (partial, source evidence base)

**Status:** intentionally partial.
- This audit was started from a broader brief covering lifecycle, proprioception, recovery, taxonomy and experiment.
- Mid-way the brief was narrowed to "what does predicate verification add to the existing system?".
- The narrowed deliverables are in [`../research_gap_audit/`](../research_gap_audit/).
- This directory keeps only what that audit cites:

| File | Content |
|---|---|
| `grasp_lifecycle.md` | Source-verified assisted-grasp create/release conditions, break-force answer, teleop vs eval differences, mechanism history (dwell window and finger freezing per version) |
| `scripts/run_collect_evidence.sh` | Read-only: re-extracts every cited source line, hashes the source files, and records git history of the mechanism and cross-tree hashes (repo / `og/src` / image 3.9.3). Run with `OG=/mnt/lustre/koa/scratch/lmoroz/og` to include the image. |
| `evidence/` | Output of the script: `cited_source_lines.txt`, `source_sha256.txt`, `negative_evidence_grep.txt`, `mechanism_history.txt`, `cross_tree_hashes.txt` |

**Not produced, on purpose:** `proprioception_baseline.md`, `recovery_controls.md`, `failure_taxonomy.md`,
`proposed_experiment.md`. Their non-duplicative content was folded into
`../research_gap_audit/unresolved_grasp_questions.md` and `../research_gap_audit/minimal_experiment.md`.

**Constraints honoured:**
- Read-only.
- No simulator launch and no GPU. The image was only read with `apptainer exec … cat`.
- No edits to `grasp_marker_inventory/` or earlier audits.
- No commits.
