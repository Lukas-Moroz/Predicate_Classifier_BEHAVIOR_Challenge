# Offline `inside` feasibility

**2026-11-30. CPU feasibility demonstrated for Task 67, boxing food after dinner.**
The recorded poses and checksum-matched USDs suffice to reconstruct the OmniGibson 3.9.2 geometric rule for
`inside(tupperware_231, fridge_dszchb_0)` across all eight local episodes. Each episode starts false, enters the
fridge once during the annotated placement window, and ends true as required by the final BDDL goal atom.
Evaluator agreement at numerical boundaries and frame-exact alignment to RGB still need independent checks.

## Evidence

The raw scene maps `tupperware.n.01_1` to `tupperware_231` (model `mkstwr`) and
`electric_refrigerator.n.01_1` to `fridge_dszchb_0` (model `dszchb`). The goal in
[Task 67 BDDL](../../../bddl3/bddl/activity_definitions/boxing_food_after_dinner/problem0.bddl) requires this grounded atom
and a closed fridge. The probe checks that atom. The two tacos, two plates, and the closed-fridge goal are outside this check.

| Raw episode | Annotated `place in` frames | First true raw row | Estimated RGB frame at row + 2 | Final cavity margin (mm) |
| --- | ---: | ---: | ---: | ---: |
| 00670010 | 6480–6780 | 6655 | 6657 | 59.644 |
| 00670020 | 5250–5550 | 5367 | 5369 | 56.424 |
| 00670030 | 5070–5280 | 5131 | 5133 | 58.432 |
| 00670040 | 5820–5996 | 5893 | 5895 | 57.480 |
| 00670050 | 6010–6196 | 6097 | 6099 | 58.084 |
| 00670070 | 5460–5790 | 5582 | 5584 | 58.895 |
| 00670080 | 5580–5817 | 5691 | 5693 | 58.638 |
| 00670100 | 5730–6016 | 5857 | 5859 | 57.211 |

All 50,558 raw rows were evaluated, yielding 46,273 false, 4,285 true, and zero unresolved by the geometric probe.
There were no regressions after entry. The final raw row was marked terminated in all eight recordings and the goal
atom was true at both the final raw row and the row estimated to correspond to the final RGB frame. The margin is
the largest minimum inward distance to any cavity hull's supporting planes, in scaled metres converted to mm.
The smallest absolute boundary margin was 0.005403 mm (episode 00670080).

## How the rule was reconstructed

- The evaluator is the repo's OmniGibson 3.9.2 at `c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3`.
  [`Inside._get_value`](../../../OmniGibson/omnigibson/object_states/inside.py#L240) first checks whether the
  center of A's world collision AABB lies in B's world collision AABB. It then ORs the tests for B's
  `fillable` or `openfillable` visual meshes. For these USD mesh volumes,
  [`GeomPrim`](../../../OmniGibson/omnigibson/prims/geom_prim.py#L210) uses SciPy's Delaunay `find_simplex >= 0`.
- The probe transforms the tupperware base's collision hull vertices by its recorded scale and per-row pose,
  then recomputes the world AABB center. Its two meta links contribute no collision meshes. The fridge has one
  base-fixed fillable link with three visual meshes. The probe verifies the identity fixed-joint attachment, applies
  the recorded nonuniform fridge scale, inverts the individual mesh transforms, and tests each cavity independently.
- The fridge base collision AABB is contained in the full articulated fridge AABB. Every cavity hit was inside the
  base AABB by at least 60.513 mm. Every cavity miss fails the predicate independently of the door position.
  This resolves the full rule for every measured row without reconstructing the door's motion. A cavity hit
  outside the base AABB would require the articulated prefilter and the probe would emit `-1`.
- Each latest-numbered `demo_*` group is scanned only up to its `state_size`. The probe requires valid root
  poses for both objects at row 0, and carries the most recent pose through skipped updates. The robot is last
  in this registry. Its grasp payload repeats the manipulated object's UUID and can contain a unit quaternion,
  so the probe rejects pose candidates at and after the robot header. For example, in episode 00670010 row 1962
  the tupperware's object entry starts at index 152, while index 294 repeats the UUID inside robot state.

## Validation limits

- The skill and final-goal checks validate the reconstructed trajectory's timing and outcome. This run used
  standalone USD and SciPy on CPU. A paired Isaac Sim 3.9.2 replay has yet to establish numerical parity,
  especially for near-boundary rows, runtime articulation transforms, and the difference between recorded
  state and the step taken during replay. The probe uses NumPy double precision for transforms and casts
  mesh-local queries to float32. Rows within a calibrated boundary band should stay uncertain for training.
- The eight skill windows agree when using the prior head offset `state_row = frame - 2`. They also agree
  at zero offset. The existing [Task 67 OPEN offset evidence](../data/evidence/offset_check_task0067.jsonl)
  covers base and door motion for 00670010. The exact offset for tupperware motion still needs a check
  against head RGB or depth. The table's RGB frames are estimates.
- The result covers one fixed-base cavity and one rigid item. Moving drawers, hinged cavity links, other mesh
  types, and different serialized layouts require their own geometry and decode checks. Closed-fridge positives
  can be physically true while visually unobservable. Training should record visibility and use `-1` when
  the observation cannot support the query. `ontop` remains dependent on contact-enabled replay.

## Reproduction

Run from `predicate_classifier/`. Raw data revision is `f9d2901112993d75684223820eec70722806c2c4`;
the published episode index and annotations are from demos revision `4f50b44796641a4d526a19d9aeadc8aa51e2f2c2`.
All eight raw episodes report OmniGibson 3.8.0 (no git hash), BDDL 3.7.0, asset archive 3.7.2rc1, and robot assets
3.8.2. The two encrypted asset MD5s match `expected_file_hash` in every episode.
This feasibility run has no training split, model, or checkpoint.

```bash
sif=/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif
python_in_sif=/opt/conda/envs/behavior/bin/python
usdlib=/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311
out=verifier_v2/data_relational

# The matching fridge asset is already in verifier_v2/data/raw/asset_versions/.
mkdir -p "$out/feasibility_assets"
apptainer exec --env PYTHONNOUSERSITE=1 "$sif" "$python_in_sif" -B \
  verifier_v2/data/scripts/fetch_asset_versions.py 9f0d57d465726976ed98138d3f8b8ca3e2186775 \
  objects/tupperware/mkstwr/usd/mkstwr.encrypted.usd "$out/feasibility_assets" \
  behavior-1k-assets-3.7.2rc1.zip
apptainer exec --env PYTHONNOUSERSITE=1 \
  --env LD_LIBRARY_PATH="$usdlib/bin:/opt/conda/envs/behavior/lib" "$sif" "$python_in_sif" -B \
  "$out/probe_task67.py"
```

[Execution log](feasibility_run.log) records per-episode groups, versions, update and rejection counts, transitions,
and geometry margins. [Asset fetch log](asset_fetch.log) records the archive member and checksum.

## Follow-up depth alignment check

On 00670010, evaluated head depth every third frame of the annotated placement and compared the projected moving
tupperware against candidate raw-row offsets −5 through +5. Among 90 frames with sufficient depth evidence,
offset −2 scored highest at 66.30% mean depth agreement, compared with 65.87% at −3, 66.00% at −1, and 65.48% at 0.
This independently supports the inherited offset for this placement. The nearby offsets score closely, so the
result does not establish frame-exact alignment for every transition or episode.
Reproduce with the same container and USD library setup above, running
`"$out/check_relational_offset.py"` in place of the feasibility probe.
[Depth alignment log](relational_offset.log)
