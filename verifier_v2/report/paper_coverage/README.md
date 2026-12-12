# Development state batch coverage

The audit covers eight task/predicate combinations across seven development tasks. It verifies that each batch published 20 complete episode tables, that sample identifiers and simulator labels match the sidecars, and that every raw row equals published frame index minus two. The CSV reports total counts alongside the training and validation pool. No reserved task labels are read.

```bash
bash verifier_v2/report/pyrun.sh paper_coverage/audit_state.py paper_coverage/state-batch.csv
```

Input allocation 15724335. [Counts](state-batch.csv) · [Audit](audit_state.py) · [Execution log](run.log)
