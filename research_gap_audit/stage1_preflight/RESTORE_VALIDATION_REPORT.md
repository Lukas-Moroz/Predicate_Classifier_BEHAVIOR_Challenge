# Real snapshot restore validation

**Status: blocked.** No real task-67 snapshot payload was available, so no simulator restore ran and no case was accepted or rejected on physical validity. Previous synthetic tests are development checks and carry no evidence about actual restoration.

| Case | Payload and provenance | Restore 1 | Restore 2 | Status |
|---|---|---|---|---|
| Task-67 phase-start at fridge opening | Exact URI, generation, checksums and writer runtime pending | Pending | Pending | Blocked |
| Task-67 failed fridge opening | Exact case, source outcome, URI, generation, checksums and writer runtime pending | Pending | Pending | Blocked |

The local task template maps `electric_refrigerator.n.01_1` to `fridge_dszchb_0` and `tupperware.n.01_1` to `tupperware_231`. The BDDL task goal includes tupperware inside that refrigerator and refrigerator closed. From the approved fixed plan, phase 18 checks `Open(fridge)`. Phase 19 checks `Inside(tupperware, fridge)` and release of the same object from both hands for two seconds after confirmed held-at-entry. Phase 20 checks `not Open(fridge)` and distinguishes an observed closure from a door that started closed. Aperture is diagnostic. Unavailable physical measurements remain unknown.

The live `restore` entry point uses the pinned `StepEvaluator`, a writer-compatible simulator, the actual task instance, and `rewind.restore(..., do_regrasp=False)`. It resets to the instance state for each of two restores and compares both to the checksum-verified serialized snapshot and to each other. The report records the full refrigerator articulation vector, fridge and tupperware root poses, assisted-grasp arm and object identities, and both live BDDL observations. A live grasp must agree with serialized attachment data and the runtime joint handle. Failed pose, articulation, or grasp checks stop the case. Set the tolerated translation, angular and door-joint drift from the approved runtime and threshold-margin protocol before comparing outcomes. Record robot/base state and synchronized render review separately before admitting a case.

The setup deliberately keeps the original snapshot and transition sidecar read-only. After the first two successful restores, require the same evidence for all 24 candidates before freezing the cohorts.

[Restore checker](restore_check.py) · [Live runner](run_preflight.py) · [Transfer manifest](SNAPSHOT_TRANSFER_MANIFEST.md)
