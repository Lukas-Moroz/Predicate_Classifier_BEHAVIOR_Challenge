# Paper submission worklist

## Claims ready for the draft

- OPEN with simulator localization beats elapsed time on 23 of 24 development folds. Cite the matched strict table and per-task figure.
- The larger encoder misses the fixed OPEN v2 improvement rule. Fine-tuning helps on both reported development evaluations, with each comparator and split stated separately.
- Paired detector crops, final goal agreement, positive-transition timing, and candidate stopping are exploratory. The stopping result belongs in the paper because it directly tests the behavioral interpretation of the frame scores.

## Evidence still due

| Priority | Deliverable | Dependency and what the paper can claim once it lands |
|---|---|---|
| 1 | Task 80 end-to-end replay proof | Review the exact recorded-asset check, contact replay, crop sheet, and sample/label provenance. A successful proof validates one episode. |
| 2 | Development label coverage table and joint model | Finish the task-33 asset recovery, approved OPEN categories, and validated unary and spatial components. Publish per-task, predicate, split, and class counts. Run the already registered joint LOTO and fine-tuning recipe after the merged pool is ready. |
| 3 | One-time reserved-task numbers | Freeze models and thresholds before the owner runs the existing commands. Keep familiar-scene development transfer and reserved new-scene transfer distinct. |
| 4 | Additional rollouts | Score the planned additional episodes with the frozen head and existing rule. Repeat the analysis with the same definitions and report differences in support and coverage. |
| 5 | Submission format and bibliography | Apply the chosen venue or course template, verify author names and citation style, and export publication figures with captions. The present draft uses the local research roadmap and has no assumed venue or page limit. |

Use the OPEN and fixed stopping figures as the main results visuals. Keep the task-level coverage inventory and predicate-specific limitations in the supplement if space is tight. See [Manuscript](REPORT_DRAFT.md), [Offline analysis protocol](paper_rollout/DESIGN.md), and [Phase 2 plan](../CODEX_NEXT.md).
