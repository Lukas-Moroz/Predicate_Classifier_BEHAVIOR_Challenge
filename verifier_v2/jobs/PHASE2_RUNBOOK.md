# Phase 2 · KOA runbook

Run commands from the predicate_classifier directory on a KOA login node. The initial proof launcher uses separate submission ledgers under `verifier_v2/jobs/`. Inspect each returned job ID and its log under `jobs/logs/`. A failed dependency leaves its children waiting. Check accounting before retrying any missing stage. [Pre-registration](DESIGN.md)

| Stage | Inputs and completion check | Estimated allocation runtime |
|---|---|---:|
| OPEN v3 recovery and comparison | Phase 0 rebuild has `work/READY` and both encoders have `loto/READY`. Run Phase 2 with `--compare-open`. The current OPEN v3 pipeline already caps each supported task at 20 media-aligned episodes. | See Phase 0 |
| Excluded OPEN categories | Initial array runs one episode for eight category candidates. Each needs a matching asset and a projected transition sheet. Inspect each sheet before approving its category. | 4–20 CPU-h proof total |
| State predicates | Six development TOGGLED_ON tasks and two FROZEN tasks. Check `state/proof/{predicate}/{task}/contact.png` and READY under `jobs/phase2_work/`. | 2–12 CPU-h proof total |
| Spatial | CPU checks named task, all pairs, wildcard evidence, recording identity and asset hashes. GPU replays with contacts. CPU crops use finalized after-step truth and the published frame offset. | 0.4–1.0 GPU-h per episode plus CPU prep and crop build |
| Joint frozen | Proof-backed components into `data_all_v1/`, SigLIP base then so400m, strict task LOTO per encoder. | Extraction about 5 GPU-h per million base crops and 28 per million so400m crops at measured reference rates. LOTO multi-day depending on rows and folds. |
| Fine-tuning | Both frozen reports ready, then cached crops → frozen initialization per fold → 30-step smoke → one epoch per fold → strict joint report. | Training estimate `folds × train rows per fold ÷ 83.7 ÷ 3600` GPU-h plus evaluation and cache. Measure and adjust wall time after smoke. |

## Proceed after the proof jobs

- **OPEN.** Inspect `jobs/open-proof-<task>-<category>/contact.png`. Put the approved proof task number in `jobs/phase2_work/open_approvals/<category>.txt`. Use `bash verifier_v2/jobs/PHASE2_expand.sh --open-batch <category>:<task> ...` for the actual batch tasks. The proof grid in `phase2_open_tasks.txt` contains the starting entries. For other tasks, use the inventory's articulated OPEN skill targets and BDDL groundings. Run `--open-proof <category>:<task>` for a further development specimen as needed. The flip-up countertop example is documented on reserved task 85. Identify a development episode with a grounded flip-up target before approving that category.
- **State.** Run `bash verifier_v2/jobs/PHASE2_expand.sh --state-batch` once all eight proof markers exist, or supply successful `predicate:task` entries for an incremental batch. The policy uses the existing raw-state decoder and inherited episode splits. Proofs may stop on missing fields, unresolved targets or non-projectable assets.
- **Spatial.** Start from `jobs/phase2_work/replay_plan.json`. Prioritize unseen development scenes with INSIDE or ONTOP goal atoms. Provide an absolute JSON request path per episode using the fields below. Staged media must be the pinned published demo chunk, raw recording, aligned RGB and depth, annotation and the existing OPEN extractor's base-pose NPZ. Use `--replay-proof /absolute/request.json` for one episode. After reviewing the proof crop sheet, put its absolute path in `/absolute/request.proof` for each related batch request and run `--replay-batch /absolute/request.json ...`. Hash mismatches and unsupported recordings must be resolved before replay. Contact replay requires a GPU. The CPU check alone verifies request, assets and state layout.
- **Joint.** Create a tab-separated manifest with header `component\tsamples\tsidecar\tproof\ttruth_column`, where each row uses absolute paths. Use `label_raw` for OPEN, `label_state` for state and `label_replay` for spatial truth. Each sidecar needs sample_id, frame_in_episode, raw_row and role. Include the repaired or completed OPEN v3 table, approved category batches, state batches and relation builds. Supply that manifest to `--joint /absolute/components.tsv`. The merge verifies source coverage and split consistency before extraction. Check `data_all_v1/coverage.parquet` and each encoder's strict results.
- **Fine-tuning.** Run `--finetune` once both frozen LOTO jobs have completed. The reported metrics use the same task folds and predicate-specific calibration. [Fine-tune registration](DESIGN.md)

## Spatial request fields

| Field | Value |
|---|---|
| `task`, `name`, `scene` | Inventory task ID, canonical task name, scene |
| `raw`, `media_root` | Absolute raw HDF5 and staged media root. Find the HDF5 below `media_root/raw/rawdata/task-NNNN/` and the corresponding base pose below `media_root/states/`. |
| `pairs` | List of `[predicate, BDDL-instance-a, BDDL-instance-b]` arrays. Resolve all intended instances for wildcard goals. |
| `wildcard_evidence` | Absolute file documenting all reviewed wildcard resolutions, when applicable |
| `assets` | Map from object model to absolute checksum-matched archived USD. Omit an override when the installed asset matches. |

The task archive must match the recording before replay. The audit found 63 development tasks with spatial goal atoms, including 53 needing recording-matched asset bindings and 14 needing old-format compatibility proof. Counts overlap. The initial queue emits those preconditions; it does not yield a completed full replay dataset. [Replay specifications](../coverage/replay_specs.json) · [Preflight evidence](../coverage/replay_preflight.json)

## Coverage limits

The coverage inventory includes the 14 reserved tasks. The launcher's model data is development-only. Reserved label-only staging still needs its own builder invocation that assigns `test_heldout_task`. For predicates whose source state is unverified, use the feasibility notes in the design and inventory. The countertop category and blocked replay assets require additional evidence. [Reservation](../overnight/HELDOUT_V3.md) · [Coverage](../coverage/INVENTORY.md)
