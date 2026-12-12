# BEHAVIOR-1K 2026 grasp-marker inventory

This investigation tracks raw simulator-state evidence, published frame metadata, and skill annotations for the same 20,000 episode paths. Each of the 100 tasks has 200 paths. The original cohort comprises tasks 0000–0049 and the new cohort comprises tasks 0050–0099.

## Inputs and reproducibility

The cached manifests in [evidence/hf_listings](evidence/hf_listings) were inherited from the recovery. Data reads use the pinned [2026 raw recording revision](https://huggingface.co/datasets/behavior-1k/2026-challenge-rawdata/tree/f9d2901112993d75684223820eec70722806c2c4) and [2026 published demo revision](https://huggingface.co/datasets/behavior-1k/2026-challenge-demos/tree/4f50b44796641a4d526a19d9aeadc8aa51e2f2c2). Raw LFS content hashes are compared with the cached 2025 manifest. A content hash match proves byte identity for the listed files.

`scripts/enrich_inventory.py` reuses the recovered marker results for 1,658 paths and opens those files for metadata only. The other paths receive range-based probes. The annotation collector reuses 1,000 recovered aggregate summaries and retrieves the source JSON to add segment fields absent from the summaries. Both collectors write separate append-only journals, skip successful enriched paths on resume, and retry failed paths for up to three passes. Logs retain attempt counts. Per-journal locks prevent concurrent writers. Leave successful rows and failed attempts in the journals. The builder selects one row per episode, favoring successful attempts.

The operational runner uses the existing `behavior` environment inside the KOA Apptainer image. In HTTP mode it caps scheduled resolves at four per second per collector and pauses when the Hub returns HTTP 429 with a retry window. The alternate run mode accepts a local shallow Git snapshot of the pinned annotation repository. The snapshot contains compressed text and LFS pointer objects. It leaves video and raw recording data on the server. All 20,000 annotation path and blob ID pairs matched the cached manifests before the local migration. With annotation reads served locally, the raw collector caps scheduled resolves at eight per second. The evidence includes [marker](evidence/enriched_markers_run.log), [annotation](evidence/enriched_annotations_run.log), and [supervisor](evidence/enriched_inventory_supervisor.log) logs.

Run commands from the project directory:

```bash
bash scripts/run_enriched_inventory.sh

apptainer exec /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif \
  /opt/conda/envs/behavior/bin/python -B scripts/build_enriched_inventory.py --partial
```

The first command resumes both collectors and runs the strict builder. The second creates a progress snapshot, including the original checkpoints when a successful enriched row is pending. The strict builder requires 20,000 matching manifest paths, 200 recordings per task, pinned revisions on successful rows, one published metadata entry per path, and successful enriched records for every path before writing final outputs. It also emits a canonical skill-segment JSONL and a marker-by-version CSV. The original partial CSVs and JSONL checkpoints remain in their original locations.

For a local annotation snapshot, fetch the pinned commit into a bare directory. With no checkout or LFS smudge, Git fetches the text and pointer objects:

```bash
annotation_git_dir=$(mktemp -d /tmp/behavior-2026-annotations.XXXXXXXX)
git -C "$annotation_git_dir" init --bare
GIT_LFS_SKIP_SMUDGE=1 git -C "$annotation_git_dir" fetch --depth=1 --no-tags \
  https://huggingface.co/datasets/behavior-1k/2026-challenge-demos \
  4f50b44796641a4d526a19d9aeadc8aa51e2f2c2
bash scripts/run_enriched_inventory.sh "$annotation_git_dir"
```

## Grasp evidence

The sampler prioritizes middle frames of gripper-close intervals and records the tested frame indices for new probes. The inherited pilot used up to 32 probes and the paced continuation uses up to six. The optimized reader fetches the first candidate alone and fetches remaining independent ranges together after a miss. The compared pilot results used identical state indices and produced identical classifications. Each positive requires a valid 19-float assisted-grasp block, finite fields, valid arm and joint codes, integral object and link indices, and unit frame quaternions. A positive identifies an assisted constraint at the recorded raw state index. Object-level labels require resolving the UUID to a unique object identity. A positive at one index leaves the rest of the episode unlabelled until a full frame scan.

A sampled miss, no close command, unsupported layout, or read error remains inconclusive for grasp classification. A full inspection can confirm absence of the serialized block over the inspected state matrix. Physical grasp can occur without a serialized block, including with recording code that omitted constraints or with physical grasping mode. The older probes use the last numbered demo group, following the default local replay exporter, and report other demo-group positives separately. Rollback groups represent discarded branches. Their counts provide context and their frames are outside the retained episode timeline.

The original version string and both Git hash fields are preserved. A full SHA from the recording attribute or the scene metadata supplies exact version evidence. If both fields contain different valid hashes, the inventory flags the conflict. Missing hashes are represented explicitly. Serializer support is established by a valid recorded block or inspection of the exact source tree when available. The local history contains assisted-grasp serialization commits `11959d0f79a7d33bb3725fe84dc12e79e0b5e24b` and `b9d82d29e07af8a05983b83f845fa62a0f51dc59`. [Upstream serialization change](https://github.com/StanfordVL/BEHAVIOR-1K/pull/2119) · [Local serializer and deserializer](../../OmniGibson/omnigibson/robots/robot.py)

## Annotation and frame domains

`skill_segments.jsonl` retains the original segment index, frame bounds, descriptions, skill types, complete object argument arrays, and manipulating-object IDs. Array positions and nulls are kept. The source `frame_duration` values are preserved without converting end boundaries. An annotation with multiple disjoint intervals emits one row per interval, retaining the original grouping and a within-group span index. Pickup, placement and articulation counts include only the skill names enumerated in the builder. The output preserves the legacy carry proxy. It also reports paired pickup and placement candidates that share an explicit annotation name, with exact scene-instance names counted separately. The pairings measure annotation intent, and repeated category names can make carry identity ambiguous.

The inventory joins raw, annotation and published episode records by task and raw episode ID. It reports raw state rows, raw action rows, HDF5 `num_samples`, published length, annotation `task_duration`, and both endpoints of `valid_duration`. A common pattern is one extra raw state row in older recordings. The local exporter loads raw state index `i` before stepping action `i` and can produce the published observation after a physics step. Action index equality is evidence for a shared sample index. A physical state can still differ by the pre-action versus post-action convention, contact settling, truncation, or filtering. [Playback loop](../../OmniGibson/omnigibson/envs/data_wrapper.py)

`scripts/audit_alignment.py` caches published episode metadata and compares selected exported action and frame-index columns against raw action arrays at candidate offsets. The optional joint check learns candidate raw columns near the serialized robot UUID on a calibration subset and scores moving joints on held-out frames. `scripts/audit_marker_frames.py` reads the state matrix, excluding other large datasets, for an explicit list of episodes and writes maximal per-arm marker segments with exclusive raw end indices. Each script retains its spot-check evidence. These checks establish indexing for the tested streams. Boundary validation requires an independent event anchor on each side of the comparison.

## Predicate evidence

| Predicate | Source and validation requirement |
| --- | --- |
| `grasped` | A structurally valid block tied to an object supplies a direct assisted-constraint positive. Validate absent frames only when the recorder and grasp mode are known to cover the target signal and the relevant rows were fully inspected. |
| `inside` | Derive from restored object pose, bounds, and required container volume geometry. Confirm asset and state-schema parity. |
| `ontop` | Derive from touching and vertical adjacency in contact-enabled replay. The visual export runs with contacts disabled. |
| `nextto` | Derive from reconstructed bounds and horizontal adjacency under the correct scene and asset geometry. |
| `open` | Derive from restored joint positions, limits, directions, and openability metadata. |

Skill descriptions provide candidate windows and object arguments for all five predicates. They cannot establish the framewise physical state or serve as negative labels. Episodes with missing or ambiguous state evidence remain candidates for semantic annotation, manual validation, or a learned classifier where reliable supervised labels can be obtained. No training or new collection is part of this phase.
