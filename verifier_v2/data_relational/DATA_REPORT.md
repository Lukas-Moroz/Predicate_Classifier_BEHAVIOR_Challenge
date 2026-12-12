# Relational predicate data

## INSIDE expansion

The expansion adds eight public demonstrations per task. It keeps all four Task 85 episodes in
`test_heldout_task`. Within each new task, the first six published episodes are training, the seventh is
validation, and the eighth is a familiar-task episode test. Existing Task 67 and 70 episodes retain their
OPEN split assignments.

| Task | Published episodes | Grounded pairs |
| --- | --- | --- |
| 50 · freeze fruit | 10000–10007 | Two tupperware containers removed from a cabinet and placed in a fridge |
| 54 · putting away toys | 10800–10807 | Eight toy figures queried against each of two toy boxes |
| 62 · halve an egg | 12400–12407 | Carving knife placed in a sink |
| 91 · store produce | 18200–18207 | Two mangoes and two pomegranates queried against each of two fridges |

The 5 mm cavity band keeps its signed margin in the sidecar. For visible, alignment-stable samples with
a resolved geometric label, a cavity-boundary flag becomes `relabeled_hard` and the sample uses that label.
Invisible rows, rows whose labels change within ±5 raw rows, and unresolved geometry remain unknown.
The existing 2 Hz stable and 10 Hz transition sampling cadence is unchanged. Both boxes or fridges are
evaluated when the goal allows either destination. Labels come from the recorded geometry for each pair.

The evaluator is pinned to the v1 OmniGibson 3.9.2 rule. Raw data revision
`f9d2901112993d75684223820eec70722806c2c4` and demos revision
`4f50b44796641a4d526a19d9aeadc8aa51e2f2c2` were fetched into `data_relational/raw/`.
Tasks 50, 54, and 62 use the checksum-matched 3.7.2rc1 USDs from the archive at revision
`9f0d57d465726976ed98138d3f8b8ca3e2186775`. Task 91 uses the installed 3.9.0rc9 USDs after
matching each recording's encrypted asset MD5. For the fixed, unarticulated Task 62 sink, the builder uses
the recorded scene root when present. Otherwise it uses the matching named partial-room template after
checking the asset version, object checksum, and scale. The knife entry precedes the robot in the
serialized registry. A later egg entry follows the robot and is outside the queried pairs.
Task 82 was excluded because its recorded cabinets put their cavities on moving drawers, which this
offline evaluator does not reconstruct.

Moving-object depth spot checks favored a −2 raw-row offset in six of seven checked episodes. In the remaining
Task 91 episode, nearby negative offsets gave almost identical depth support. The build uses −2 with a ±5-row
transition uncertainty band. This spot check does not establish frame-exact alignment across all episodes.
[Task 50 and 91 alignment](task0050_0091_offset_check.log) · [Task 54 alignment](task0054_0062_offset_check.log)
· [Task 62 alignment](task0062_offset_retry.log)

### Version 2 counts

Version 2 contains **56,765 rows across 52 episodes and seven tasks**. It has **3,958**
positive training rows, up from 336. Overall there are 6,554 true, 26,971 false, and
23,240 unknown examples. The release restores 17 visible, alignment-stable cavity-boundary labels.
Task 85 remains the only INSIDE task held out in full.

| Split | Container | Unknown (−1) | False (0) | True (1) |
| --- | --- | ---: | ---: | ---: |
| Train | cabinet | 1,776 | 4,271 | 487 |
| Train | fridge | 6,168 | 8,835 | 2,017 |
| Train | microwave | 1,836 | 1,737 | 156 |
| Train | sink | 731 | 664 | 305 |
| Train | toy box | 4,892 | 3,084 | 993 |
| Validation | cabinet | 219 | 768 | 136 |
| Validation | fridge | 1,806 | 1,308 | 368 |
| Validation | microwave | 135 | 340 | 38 |
| Validation | sink | 156 | 152 | 74 |
| Validation | toy box | 1,877 | 323 | 100 |
| Episode test | cabinet | 234 | 623 | 134 |
| Episode test | fridge | 1,258 | 2,246 | 418 |
| Episode test | microwave | 395 | 420 | 35 |
| Episode test | sink | 55 | 154 | 29 |
| Episode test | toy box | 611 | 768 | 188 |
| Held-out task | sink | 1,091 | 1,278 | 1,076 |

The validator checked matching sample IDs and schema, all 16 shared OPEN episode assignments,
unknown labels for rows marked invisible, and RGB crop decoding on 42 examples. Visual spot checks
show some targets are small or partially obscured. Depth support from projected boxes is approximate.

[Samples](samples.parquet) · [Signed-margin sidecar](samples_extra.parquet) · [Checksums](dataset.sha256)
· [Validation log](inside_v2_validate.log) · [RGB crop sheet](inside_v2_sample_crops.png)
· [Builder source hashes](inside_v2/code.sha256)

### Rebuild the expansion

Use the `py` and `pyusd` arrays defined under **Rebuild** below. This invocation assumes the matching USDs
are in the recorded archive, local, or shared paths. Per-episode manifests in the build logs list the
asset hashes, recording versions, and source files.

```bash
"${py[@]}" "$out/fetch_inside_tasks.py" 50 54 62 91 --episodes 8 --stage all
for task in 50 54 62 91; do
  "${pyusd[@]}" "$out/expand_inside.py" build "$task" "$out/rebuild_inside_v2_task$task" --workers 2
done
"${pyusd[@]}" "$out/expand_inside.py" assemble "$out/rebuild_inside_v2" \
  "$out/rebuild_inside_v2_task50" "$out/rebuild_inside_v2_task54" \
  "$out/rebuild_inside_v2_task62" "$out/rebuild_inside_v2_task91"
"${py[@]}" "$out/verify_samples.py" "$out/rebuild_inside_v2" "$out/rebuild_inside_v2_crops.png"
```

[Task 50 build](inside_v2_task50.log)
· [Task 54 build](inside_v2_task54.log) · [Task 62 build](inside_v2_task62_final.log)
· [Task 91 build](inside_v2_task91.log) · [Original dataset regression check](inside_v2_legacy_compare.log)

## INSIDE version 1 evidence

The dataset uses CPU-reconstructed `inside` labels for 20 episodes across three tasks. Each sample is a head
RGB frame, a padded projected union crop, and one grounded natural-language query. Projection uses simulator
poses and geometry and is an oracle-grounding upper bound. [Feasibility and Task 67 transition evidence](FEASIBILITY.md)

| Task | Episodes | Target pairs | Other negatives |
| --- | ---: | --- | --- |
| 67 · boxing food after dinner | 8 | Tupperware–fridge | Tupperware–cabinet after removal |
| 70 · thawing frozen food | 8 | Plate placed in microwave | Other plate–microwave and plate–fridge |
| 85 · putting dirty dishes in sink | 4 | Both plates and both bowls–sink | Same pairs before placement |

Tasks 67 and 70 reuse the OPEN dataset splits for the same published episodes. Task 85 is held out in full.
Frame indices in the parquet are video-file-global. The sidecar records episode-local frame indices, raw rows,
asset hashes, recording versions, geometry margins, and visibility evidence. The label column uses `1` for true,
`0` for false, and `-1` for unknown. The latter rows are retained for diagnostics and excluded by the model's
training loader.

## Samples and validation

[Version 1 samples](samples_v1.parquet) · [Version 1 sidecar](samples_extra_v1.parquet) · [Version 1 checksums](dataset_v1.sha256)

| Split | Episodes | True (1) | False (0) | Unknown (−1) |
| --- | ---: | ---: | ---: | ---: |
| Train | 12 | 336 | 5,197 | 2,658 |
| Validation | 2 | 63 | 953 | 286 |
| Held-out episodes | 2 | 64 | 1,190 | 590 |
| Held-out Task 85 | 4 | 1,075 | 1,274 | 1,096 |
| **Total** | **20** | **1,538** | **8,614** | **4,630** |

All 32 grounded target trajectories start false and finish true in the raw geometry. All 16 Task 67 and
70 first entries agree with the published `place in` window. In Task 85, eight first entries occur during
`place in` and eight during the following dish-stacking `place on` phase. Stacking in the sink can satisfy
the geometric `inside` atom. The phase check uses the inherited frame offset.

The parquet matches the OPEN table's Arrow schema and passed the model's existing sample loader.
All 16 shared episodes match their OPEN split. Native RGB decoding succeeded for 18 stratified crops
from distinct episodes within each task and label. The crop review shows initial placement examples
and visible positives for each task. Some negatives show a pair member only partially, consistent with
the limitations of box-based depth evidence. The training split is negative-heavy at about 15.5:1.

## Label and crop configuration

- The evaluator rule is pinned to OmniGibson 3.9.2 at `c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3`.
  Grounding comes from each recording's BDDL scope. Rigid item collision meshes and base-fixed
  cavity meshes come from encrypted USD inputs whose checksums match each recording.
  Every resolved geometric positive passes the base collision AABB prefilter, which is sufficient
  to pass the full articulated container prefilter. A cavity hit beyond the base prefilter is uncertain.
- Recordings report OmniGibson 3.8.0, BDDL 3.7.0, and robot assets 3.8.2. Tasks 67 and 70 use
  object assets 3.7.2rc1. Task 85 records assets 3.9.0rc9 and uses local USD files with matching per-object
  checksums. Task 85's fixed sink is omitted from the recording registry. Its exact named partial-room
  scene template supplies the root pose, with version, model checksum, and scale checks against the recording.
  The template SHA-256 is `4cc00ac0693c128e9ba74db751ef3bfb9d8a530de015c9666fae9b698551f8be`.
- The builder samples at 2 Hz in stable periods and 10 Hz within one second of a geometric label change.
  It uses the inherited head offset of −2 raw rows. The Task 67 moving-object depth check supports
  that offset, with close scores on adjacent offsets. Rows whose label changes within ±5 raw rows
  or lies within 5 mm of a cavity boundary are marked uncertain. The exact per-task transition offset
  remains unverified for Tasks 70 and 85.
- Crops use projected local collision bounds. The articulated container bounds use the USD rest pose as
  an approximation. Both members must project into the image. Visibility uses released linear depth as
  a check on both boxes, with a closed-door gate for positive articulated-container pairs (any joint above 0.2 radians in absolute value). This is
  approximate evidence, especially for thin objects, occlusions, and overlapping surfaces. Crop and
  visibility checks use privileged geometry. The video and query are the model inputs.
- Nearby plausible pairs contribute only geometry-negative examples as distractors. A distractor pair
  that was initially true can contribute examples after removal. No unverified pairs are forced false.

## Rebuild

Run from `predicate_classifier/`. The shared Task 67 and 70 inputs in `verifier_v2/data/` are read-only.
The two dataset revisions and the USD archive pin are documented in [FEASIBILITY.md](FEASIBILITY.md).
The Task 67 tupperware and Task 70 plate (`objects/plate/kkmkbd/usd/kkmkbd.encrypted.usd`) require the
3.7.2rc1 encrypted members, already present in `feasibility_assets/`. The other 3.7.2rc1 USDs used by the
builder are in the shared data assets. The local KOA asset tree supplies the matching Task 85 inputs.

```bash
out=verifier_v2/data_relational
sif=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
python_in_sif=/opt/conda/envs/behavior/bin/python
usdlib=/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311
py=(apptainer exec --env PYTHONNOUSERSITE=1 "$sif" "$python_in_sif" -B)
pyusd=(apptainer exec --env PYTHONNOUSERSITE=1 --env OPENBLAS_NUM_THREADS=1
       --env LD_LIBRARY_PATH="$usdlib/bin:/opt/conda/envs/behavior/lib" "$sif" "$python_in_sif" -B)

"${py[@]}" "$out/fetch_task85.py"
mkdir -p "$out/task85_states"
for raw in "$out"/raw/rawdata/task-0085/*.hdf5; do
    name="$(basename "$raw" .hdf5)"
    "${py[@]}" verifier_v2/data/scripts/extract_states.py "$raw" "$out/task85_states/${name#episode_}.npz"
done
"${pyusd[@]}" "$out/build_inside.py" "$out/rebuild_inside" > "$out/rebuild_inside.log" 2>&1
"${py[@]}" "$out/verify_samples.py" "$out/rebuild_inside" "$out/rebuild_crops.png" \
    --trajectory-log "$out/rebuild_inside.log"
```

[Task 85 download log](task85_fetch.log) · [Build log](inside_build_v2.log)
· [Sample validation log](sample_validation_final.log) · [RGB crop spot checks](sample_crops_diverse.png)

## Contact replay

The GPU job uses the same 3.9.2 checkout and restores the official Task 67 scene configuration with contacts
enabled. It records `inside` before and after the propagation step. It records `ontop`, `nextto`,
`touching`, and directional `under(plate, sink)` after the step for both plate–sink pairs. Raw rows,
callback counts, and per-state callback coverage are explicit. The target tupperware,
fridge, plates, and sink are bound from archived USDs and checked against the demo's asset hashes before launch.
Other scene assets and the robot use the KOA asset tree. Job 15683679 wrote paired labels through
raw row 3800 of 7196 before a Vulkan GPU crash. The requeued launch hit its existing run directory.

The current launcher starts each Slurm retry in a separate directory with a restart suffix and binds prior
results read-only. The replay disables cameras and per-row rendering, preserving physics and contacts and
the rendering needed for simulator lifecycle operations. It restores simulator state by warming up from the
start of the sparse recorded timeline. During warm-up it fills missing `nextto` and `under` values
for the 3,801 historical rows and copies the measured touch value into a standalone `touching` atom.
The prior values are preserved and the last 10 completed label pairs are checked against the new
measurements before continuing with new labels at raw row 3801. An interrupted final pair is discarded.

The validator checked the historical prefix against the pinned recording hash and target assets in the same
behavior container used by the launcher. CPU restart fixtures also verified partial-tail handling,
continuation, and failure on overlapping labels that disagree. The GPU continuation and full episode
completion remain unverified. [CPU restart and relation preflight](replay-cpu-relations-check-v1/preflight.log)
· [Replay inputs and code hashes](replay-cpu-relations-check-v1/inputs.sha256)

The KOA submission for this particular continuation is:

```bash
cd verifier_v2/data_relational
sbatch replay_relations.sbatch ../data/raw/rawdata/task-0067/episode_00670010.hdf5 \
  replay-15683679/results/relations.incomplete.jsonl
```

A complete run publishes `relations.jsonl`. The remaining Task 67 episodes are pending a clean first GPU
completion.

## Relational (ontop / nextto / touching / under) label rule, v2 — decided 2026-12-01 (user)

Written before the builder change. Applies to `build_relational_v2.py` and every `ontop_v2*` output.

1. **Label = the replay's simulator value** for that plate/item–container instance at the aligned frame
   (frame `f` ↔ raw state row `f − 2`: `ROW_OFFSET = -2` imported from `build_inside.py`, `r = f + ROW_OFFSET`; same constant as ontop_v1 and the INSIDE builder. An earlier draft of this line wrongly said f+2.). The value is 0/1 from the
   contact replay, never from geometry or from neighbouring rows.
2. **`-1` only if the simulator value is genuinely unknown** (no `after_step` value for that row/pair). The builder asserts every
   (predicate, pair, raw row) has a value, so a correct build has **zero** `-1` labels. Rows the builder cannot project or whose crop is
   under the minimum size are not emitted at all (sampling, unchanged from v1); that is not a label decision.
3. **Removed from v1:** the ±5-row `-1` rule, "not visible → -1", any window-majority relabeling, and dropping of
   `conflicting_referent` rows.
4. **Flags (never change the label, kept in `samples.parquet` `flags` and the sidecar):**
   - `not_visible`: depth check says the item or container is not seen in the crop (unchanged test).
   - `offset_ambiguous`: the replay label is not constant over raw rows r−5…r+5 (an alignment error of ≤5 rows could change it).
   - `flicker`: ≥2 label flips inside r−5…r+5 (contact chatter, not a single transition). Implies `offset_ambiguous`.
     `window_true_frac` (sidecar) is the fraction of true labels in that window.
   - `conflicting_referent`: another item with the same predicate and container in the same frame has the opposite label and a crop with IoU > 0.5
     (the query "the plate …" cannot say which one). Sidecar column and `flags`.
5. Training filters (e.g. excluding `not_visible`) are a separate, downstream choice; evaluation uses all rows.
6. Task 85 is `test_heldout_task`. Other episodes keep the split they have in OPEN / INSIDE v2 / state data (builder asserts no conflict).
7. **Pending visual check:** the task-70 `chicken_breast_81` / `plate_79|plate_78` pairs. Earlier crops showed "label 1" tiles with an empty plate
   and no visible chicken. Rows of that pair carry sidecar `needs_visual_check = True`; labels stay as simulated.

### Task-67 regression of the truth rule vs ontop_v1 (2026-12-01; `ontop_v2_truth_regress67/`, script and output `ontop_v2_truth_regress67_compare.log`)
Alignment: both builders use `r = f + ROW_OFFSET` with `ROW_OFFSET = -2` (raw state row f−2); the two builds have identical sample_ids (28,864), raw rows and crops.
**Agreement on rows where v1 label ≠ −1: 25,315 / 25,315 = 100%** (ontop 6,563; nextto 5,407; touching 6,543; under 6,802). Threshold was 99%.

| predicate | v1 −1 / 0 / 1 | v2 −1 / 0 / 1 |
|---|---|---|
| ontop | 653 / 5138 / 1425 | 0 / 5289 / 1927 |
| nextto | 1809 / 3412 / 1995 | 0 / 4376 / 2840 |
| touching | 673 / 4963 / 1580 | 0 / 5124 / 2092 |
| under | 414 / 6802 / – | 0 / 7216 / – |

The 3,549 former −1 rows now carry the replay value (ontop 151 neg / 502 pos). Flags (all predicates, 28,864 rows): not_visible 1,656; offset_ambiguous 1,904;
flicker 853; conflicting_referent 2,340; flag-free 23,322. `under` still has no positives.

### `ontop_v2/` (built 2026-12-01; all replayed tasks; `ontop_v2_build.log`, `ontop_v2_validate.log`)
Command: `build_relational_v2.py ontop_v2 --tasks 67 70 85` (run via `run_ontop_v2_truth.sh`, `pyusd` array above). 20 of 20 episodes (67: 8, 70: 8, 85: 4), none skipped.
117,032 rows (67: 28,864; 70: 70,488; 85: 17,680), **0 labels = −1**, unique sample_ids, schema == samples.parquet, task-67 part identical (`DataFrame.equals`) to `ontop_v2_truth_regress67/`.
Splits: task 85 → `test_heldout_task` (4 episodes); tasks 67/70: 6 train / 1 val / 1 test episodes each; all 20 episodes shared with INSIDE have the same split (0 mismatches).
ontop labels per pair (0/1): 67 plate_232 2692/975, plate_233 2597/952; 70 chicken/plate_79 6328/9578, chicken/plate_78 1716/0; 85 bowl_135 841/100, bowl_136 639/584, plate_133 1175/1, plate_134 873/207.
ontop flag counts (not_visible / offset_ambiguous / flicker / conflicting_referent): 67 414/239/140/544; 70 2460/8291/6985/0; 85 1010/147/92/1459.
sha256: `ontop_v2/dataset.sha256`. Crop sheet: `ontop_v2/crop_sheet.png` (38 tiles; `crop_sheet_v2.py`).
**Open items (unverified):** (a) task-70 chicken/plate: `needs_visual_check` is True for all 70,488 task-70 rows (every task-70 pair involves the chicken). On the sheet several tiles show the chicken
clearly on a held plate yet labelled 0 (ep14003 f28613, ep14006 f56838, both unflagged), and the chicken ontop positives 9,578 vs 6,328 negatives are dominated by contact chatter (8,291 offset_ambiguous rows).
Whether the simulator `ontop` is wrong there (e.g. the plate is lifted so the chicken is not "supported", or a threshold issue) or the label is right is not resolved. Needs a visual check by you.
(b) Referent ambiguity ("the plate" with two plates) is flagged, not resolved. (c) task-85 plate_133 has 1 positive ontop label; `under` has no positives anywhere.
