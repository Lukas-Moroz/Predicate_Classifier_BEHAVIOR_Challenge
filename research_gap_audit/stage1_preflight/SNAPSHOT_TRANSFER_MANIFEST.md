# Task-67 snapshot transfer manifest

**Status: blocked on authenticated read access.** [Discovery manifest](snapshot_manifest.tsv) records the source keys and unresolved fields. An authenticated listing is required to identify exact episode, case, state-file URI, object generation, and SHA-256. No payload files were transferred.

The current terminal has no `gcloud`, `gsutil`, readable configured Google application credentials, or authenticated KOA login. Anonymous task-67 snapshot and harvest listings returned HTTP 401. The episode manifest returned HTTP 403. A search of locally accessible working directories found task-instance templates, which provide scene layout. A task-instance template carries no evidence that the fridge and grasp reflect either requested phase start. [Access recheck](access_recheck_20261130T013904Z.log)

## Stage the first two cases

1. On an authenticated workstation with read access to `gs://behavior-26`, run `bash transfer_task67.sh discover /path/to/new-task67-discovery -`. Inspect only task-67 metadata. For the demo case, choose a `phases.json` whose semantic sequence is **move to the fridge → open the fridge door → place the tupperware in the fridge → close the fridge door**, with the scoped tupperware already held at open entry. Follow the opening phase's `snapshot` file reference. Recording-local indices can differ from fixed-plan index 18. Exclude the planner-source demo, instance 298.
2. From the harvest indexes, choose a failed **open the fridge door** attempt. Follow the exact snapshot URI in its case or export provenance. Verify task and opening label, source attempt and outcome, matching instance, and the snapshot's writer/runtime revision. Use the approved failed-open eligibility and retain its actual grasp state.
3. Create a text file of exact GCS URIs, one per line. Include the two snapshot payloads, the demo episode and group manifests and its `phases.json`, and the failed case's `case.json`, `failure_mark.json`, `result.json`, `export_provenance.json`, source rollout `result.json` and `detector.jsonl.gz`. Include each `transition_objects.json` next to the snapshot when present, preserving relative layout. Obtain the simulator/container and scene/asset revision evidence from the team on the same transfer.
4. Run `bash transfer_task67.sh fetch /path/to/new-task67-payload exact-uris.txt`. It downloads each exact generation, records hashes and source keys in `transfer.tsv`, and writes `SHA256SUMS`. Copy the new bundle to an isolated shared directory on KOA and run `sha256sum -c SHA256SUMS`. Retain the source bundle and original objects.

The initial two accepted cases can count toward cohort entry only under the approved eligibility and split rules. Derive the remaining selections from authenticated inventories using the same provenance. Calibration requires four demo starts and four failed starts. The paired cohort requires eight of each. Keep source instances together across splits and document exclusions. Current inventory is **0 of 24 verified**, and there is no frozen assignment.

[Transfer script](transfer_task67.sh) · [Approved manifest requirements](../STAGE1_EXECUTION_CHECKLIST.md)
