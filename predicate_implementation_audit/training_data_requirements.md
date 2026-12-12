# Training data requirements: inside / ontop / nextto / open

This document proposes how to obtain labelled training data for the four predicate classifiers from existing
BEHAVIOR data. **No data has been generated.** The APIs listed are verified to exist in the code (IDs refer to
`source_references.md`). The pipeline, sampling ratios, and checks are proposals and have not been run.

## 0. Bottom line

1. **Reliable simulator labels can be extracted without manual annotation**, by replaying the released raw
   HDF5 demonstrations and querying the same object states the evaluator uses (S4–S6, S60–S63). Three
   conditions apply:
   - **Contacts on.** Replay with `include_contacts=True`. The official observation replay script uses
     `include_contacts=False`, which sets `gm.VISUAL_ONLY = True` and disables every collision shape
     (S62, S64). Under that setting:
     - `Touching`, and so `ontop`, can never be True.
     - The legacy ray casts behind `nextto` and `ontop` are PhysX scene queries that need collision shapes
       (S16).

     `inside` and `open` do not depend on contacts or ray casts, so they are unaffected in principle.
     **This was not run**, so it must be checked (§5).
   - **Pinned version.** The challenge recommends `v3.9.2` for replay (`docs/challenge/updates.md`). The
     repo and `og/src` are byte-identical to it for all predicate code. The image's built-in 3.9.3 source
     has the same rules, with small differences (README §2.3). Label with one version and record it.
   - **Validate before use.** At the final frame of each demo, every goal atom should be True (§5).
2. **Existing local rollouts are not usable for labels.** `og/out/*` (pi0.5 evaluations) contain only an
   MP4 and a summary JSON (`success`, `q_score.final`, distances). They have no per-step state.
3. **Simulator truth is not the same as visual truth.**
   - The simulator labels `inside(A, closed_fridge)` as True whether or not A is visible.
   - Each sample should therefore carry visibility and evidence fields (§4), so the classifier can be
     trained and evaluated on observable cases while the tracker handles the rest.

## 1. Data sources

| Source | Contents | Use |
|---|---|---|
| `behavior-1k/2026-challenge-rawdata` (HF, 1.44 TB) | Raw HDF5 for 20,000 teleop demos (100 tasks × 200). Serialized full sim state at every step (S60), plus actions, transitions, and init metadata. | **Label source**, via state replay. |
| `behavior-1k/2026-challenge-demos` (HF, LeRobot v3, 3.27 TB) | RGB and `depth_linear` for the head (720²) and two wrists (480²); proprioception, actions, camera poses; per-episode language and **skill annotations** (31 skills, e.g. *place in*, *place on*, *open door*, *close drawer*). | **Observation source**, with weak temporal anchors. |
| `og/data/2026-challenge-task-instances` (local) | Per-task scene templates. `metadata.task.inst_to_name` maps each BDDL instance to a sim object. `task.jsonl` gives 200 episodes per task. | Instance-to-object mapping and wildcard expansion. The audit used instance 0. Each demo's own recorded scene/task metadata should be preferred. |
| `bddl3` (repo) | Goal definitions. `object_inventory.json` lists which models own `fillable`/`openfillable` volumes. | Candidate generation (§3). |

**Scale.**
- The 55 fully covered tasks contain 11,000 demos and about 132 M frames at 30 Hz (`task.jsonl`).
- Labels are cheap to compute per frame, because they are state queries.
- Training frames must be subsampled heavily (§3.6).

**Not used: the local pi0.5 eval outputs.** They contain no state.

## 2. Labelling pipeline (proposed)

```
for each raw HDF5 episode (task in the 55 covered tasks):
    env = HDF5PlaybackWrapper.create_from_hdf5(            # S61
        input_path=..., output_path=...,
        include_contacts=True,                             # REQUIRED for ontop / nextto (S62)
        include_robot_control=False,
        robot_obs_modalities=["rgb", "depth_linear", "seg_instance_id", "bbox_2d_loose"],  # S65, optional
        robot_sensor_config=<same cameras as the released data>,
        n_render_iterations=1)
    compiled goal  := env.task.compiled_task (wildcards already expanded by OmniGibson)   # S3, S9
    scope          := env.task.object_scope   (instance name -> sim object)              # S6
    candidates     := goal atoms ∪ distractor pairs (§3)
    env.playback_episode(episode_id, record_data=<obs needed?>,
                         post_state_update_callback=label_fn)                            # S63
label_fn (called after each restored + stepped state):
    for (pred, A, B) in candidates:
        y      = evaluate_bddl_predicate(PredClass, A, B)      # identical code path to the evaluator (S5)
        margin = predicate-specific evidence (§4)
        vis    = per-camera pixel count / occlusion ratio of A, B (from seg_instance_id / bbox_2d_loose)
        write row
```

**Cost options.**

- **(a) Labels only.**
  - Replay with no cameras, or render nothing, and write label rows keyed by `(episode, frame)`.
  - Join them to the released LeRobot RGB-D frames.
  - This assumes LeRobot frame *i* corresponds to HDF5 step *i*. That is plausible, because `replay_obs.py`
    builds the LeRobot data from the same playback loop (S64), but **it must be verified** by comparing
    proprioception streams.
- **(b) Labels plus extra modalities.**
  - Also render `seg_instance_id` / `bbox_2d_loose` for visibility labels.
  - This can be limited to the sampled training frames.
- **(c) Cheap approximate visibility.**
  - Project each object's 3D AABB into the released camera poses.
  - Compare against the released depth for occlusion.
  - Use this when rendering segmentation is too expensive.

The released LeRobot data contains RGB and depth only, with no segmentation (`docs/challenge/dataset.md`).

**Replay physics caveat.**
- With `include_contacts=True`, playback switches to 1000 Hz action, physics, and render frequency.
- Each frame then takes one small physics step after `load_state` (S62, S63), so labels describe the state
  about 1 ms after the recorded one.
- Sleeping bodies keep their last awake contact value (S13).
- This should be faithful, but it is the main source of label noise to measure (§5).

## 3. Candidate pairs and sampling, per predicate

Notation: **margin** is the predicate's signed distance to its decision boundary (§4). It drives hard-negative
mining.

### 3.1 `inside(A, B)`

| | Strategy |
|---|---|
| **Positives** | Goal atoms once satisfied, mostly late in an episode. Objects that start inside containers, wherever a task's `:init` contains `inside` atoms (not counted here). Every frame between a *place in* skill and the next *pick up from* skill on the same object. |
| **Negatives** | <ul><li>A resting on top of the closed container or its lid.</li><li>A beside the container.</li><li>A in a different container (same or different category).</li><li>A in the robot's hand over the opening.</li><li>Goal objects before placement.</li></ul> |
| **Hard negatives** | <ul><li>Prefilter passes but volume fails (A's center inside B's AABB but outside the fillable hull). Examples: on a cabinet top inside its AABB, in front of an open fridge, in a door-shelf gap.</li><li>A's center just above the volume top (heaped items; tall bottles in short buckets).</li><li>A dropped and falling into the container.</li><li>A in an adjacent compartment of a multi-cavity object.</li></ul> |
| **Hard positives** | <ul><li>Long objects protruding from the container (only the center counts, S22).</li><li>Containers with openfillable volumes (3 bookcases, 2 trash cans among the goal containers), which may over-approximate (S26).</li></ul> |
| **Containers** | 44 distinct goal-container models in the 55 tasks (39 fillable, 5 openfillable). 158/465 atoms are in articulated containers (fridges, cabinets, toolbox, car, recycling bins, hinged jar). Distractor containers: every scene object whose model has a `fillable`/`openfillable` meta-link (`object_inventory.json`), restricted to the same room. |
| **Visibility strata** | <ul><li>(i) A visible inside an open container.</li><li>(ii) A partly hidden by container walls.</li><li>(iii) **A invisible**: closed door, deep bin, or out of view. 87/465 goal atoms (12 tasks) have containers that must also end closed.</li></ul>Keep (iii) as a labelled-but-unobservable class: use it for tracker evaluation and exclude it from (or mask it in) classifier loss. |
| **Temporal** | Label flips cluster around *place in* / *pick up from* skills and door closing (which flips visibility, not the label). Sample windows of ±1 s around each flip. |

### 3.2 `ontop(A, B)`

| | Strategy |
|---|---|
| **Positives** | Settled frames after *place on* / *place on next to*. Init-time objects on furniture. Stacked pairs (`comic_book` on `comic_book`, hardbacks, notebooks, plates appear as goal supports). |
| **Negatives** | <ul><li>A held above B (no contact).</li><li>A on C on B: a negative for (A,B) and a positive for (A,C), because the relation is non-transitive (S30).</li><li>A leaning on B from the side.</li><li>A under B.</li><li>A on a shelf of B with B also above A (the up-ray vetoes it).</li><li>A on the floor next to B.</li></ul> |
| **Hard negatives** | <ul><li>Hover within 0–3 cm: the frames just before release or just after lift-off.</li><li>Overhang, where A touches B but A's center is not over B.</li><li>Contact with B through a thin intermediate object.</li></ul> |
| **Support categories** | 21 support categories among the 55 tasks. About 40% are fixed or kinematic (floors, beds, desks, countertops, sinks); there are no kinematic-kinematic pairs (`evidence/`). Add distractor supports: every object hit by A's downward ray. |
| **Temporal** | Touching flips at grasp and release. Treat the ±k frames around a flip as a separate "transition" bucket (eval only, or down-weighted), because millimetre contact is not visually decidable. |

### 3.3 `nextto(A, B)`

| | Strategy |
|---|---|
| **Positives** | Goal arrangements: cutlery–plate, glass–bottle, cans in a row, tiles, coffee-station items, eggs–trees, bags–sofa. Plus random scene pairs that satisfy the rule. |
| **Negatives** | Same pairs with gap > threshold. Stacked pairs: gap = 0, but no horizontal ray hits. Far pairs. |
| **Hard negatives / positives** | <ul><li>`gap / threshold` in [0.8, 1.25].</li><li>Gap below threshold but no ray hit (thin B between the 22.5° rays; vertically offset objects).</li><li>Intervening object C between A and B: the simulator ignores occluders (S15).</li></ul> |
| **Scale** | Estimated thresholds: **3.2–4.2 cm** for tableware, cans, glasses, and sandals; 7–10 cm for coffee-station items and tiles; 20–96 cm with furniture or trees (`evidence/`). Stratify by threshold bucket, so trees and furniture do not dominate (78/123 goal atoms are egg–tree pairs). |
| **Targets** | Store `gap`, `threshold`, and the ray-hit flags. Consider training a regressor of `gap/threshold` plus a ray-alignment head, instead of only a binary label. |

### 3.4 `open(A)`

| | Strategy |
|---|---|
| **Positives** | Frames between *open door/drawer/lid* and the matching *close ...* skill. Any init-time open articulated objects. Goals only ever require "closed", so positives come from mid-episode states. |
| **Negatives** | Closed states, which are the majority of frames. |
| **Hard examples** | <ul><li>Openness fraction in [0.02, 0.10] (threshold 0.05, S50).</li><li>Multi-door or multi-drawer objects with only one part ajar. The object is open if *any* relevant joint is open (S53).</li><li>Robot arm occluding the door.</li><li>Side views of doors.</li></ul> |
| **Targets** | Store the per-joint fraction `(q − closed_end)/(open_end − closed_end)` and its maximum, read from `joint.lower_limit/upper_limit` at runtime. Train on binary `open` plus an auxiliary continuous openness target. |
| **Models** | 13 open-target models in the 55 tasks. Only 3 have `openable_joint_ids` in `misc/metadata.json`. If the USD metadata matches (S19, unverified), the other 10 use *all joints, closed at the lower limit* (S52). For these models, log the joint list and limits once, and confirm the joints are doors, drawers, or lids. The car (8 links) is the main risk. Add distractor openables: all scene objects with an `Open` state in view. |

### 3.5 Shared axes

- **Object categories.** Hold out object *models*, not just frames. Report per-category metrics for
  containers, supports, and openables.
- **Scenes.** 7 scene models. Each task lives in one scene, so a scene hold-out is also a task hold-out.
  Use three splits:
  - (i) random episodes, for in-distribution results;
  - (ii) held-out scene(s);
  - (iii) held-out container/openable models.
- **Viewpoints.**
  - Head camera, 720²: global context.
  - Two wrist cameras, 480²: close-up during manipulation, often occluded.
  - Train on all three and report per camera.
  - Extra external cameras (S61, `external_sensors_config`) are allowed only for analysis or augmentation.
    They are not robot observations.
- **Occlusion.** Per object and camera: pixel count (`seg_instance_id`) and occlusion ratio
  (`bbox_2d_loose`, S65). `ObjectsInFOVOfRobot` (S66) is too coarse, because one pixel already counts.
- **Entering and leaving the relation.** Build a label timeline per (episode, pair). Extract flip events, and
  sample stable segments and flip windows separately. Preserve true regressions (an object removed again,
  a door reopened) for tracker evaluation.
- **Temporal transitions.**
  - Keep short clips (e.g. 8–16 frames at 5–10 Hz) around flips for temporal models.
  - Keep single frames from stable segments for the frame classifier.

### 3.6 Sampling and balance

- Consecutive frames are near-duplicates. Sample with a stride (e.g. ≤2 Hz in stable segments), cap samples
  per (episode, pair, segment), and oversample the margin bands above.
- Balance per predicate, roughly 1:1 positive:negative, with about 30% of negatives being hard negatives.
  Keep the natural distribution for a calibration and evaluation split.
- Keep the goal-atom subset as a separately reported evaluation slice, since it is what the tracker consumes.

## 4. Proposed label record

One row per (episode, frame, camera, predicate, arguments):

| Field | Notes |
|---|---|
| `episode`, `task`, `scene`, `frame`, `t`, `camera` | |
| `predicate`, `inst_A`, `inst_B`, `obj_A`, `obj_B`, `category_A/B`, `model_A/B` | BDDL instance and sim name |
| `y_sim` | `evaluate_bddl_predicate` output (S5) |
| Evidence and margins | <ul><li>`inside`: `prefilter`, `in_volume`, distance of A's center to the hull, volume type.</li><li>`ontop`: `touching`, `below`, `above`.</li><li>`nextto`: `gap`, `threshold`, `ray_A→B`, `ray_B→A`.</li><li>`open`: per-joint fraction, max fraction, joint count, annotated flag.</li></ul> |
| `pix_A`, `pix_B`, `occl_A`, `occl_B`, `in_frustum_A/B` | Visibility |
| `evidence_visible` | Derived. Examples: `inside` needs A and the container opening visible; `ontop` needs A and B visible; `open` needs the articulated part visible. |
| `segment_id`, `frames_since_flip`, `skill_at_frame` | Temporal context; skills come from the LeRobot annotations |
| `sim_version`, `replay_config_hash` | Provenance |

## 5. Checks before training (proposed)

1. **Goal consistency.** At the last frame of each successful demo, `compiled_task.check_goal` is True, and
   every goal atom's `y_sim` matches.
2. **Determinism.** Two replays of the same episode give identical label timelines.
3. **Contacts on vs off.** Replay a few episodes both ways. Expect `inside`/`open` to be identical and
   `ontop`/`nextto` to collapse to False with contacts off. This confirms §0.1.
4. **Version check.** Re-label a sample with the image's 3.9.3 tensorized states. Diffs are expected only
   from the vertical-ray origin and primitive-typed volumes (README §2.3).
5. **Frame alignment.** Confirm that LeRobot frame *i* corresponds to HDF5 step *i* (compare proprioception).
6. **Unannotated openables.** At runtime, list the joints used for each of the 10 models flagged in
   `evidence/`.
7. **Optional human spot check.** About 200 near-boundary frames per predicate, to quantify sim-vs-human
   disagreement. This measures the visual ceiling. It is not needed for labels.

## 6. API summary

| Need | API | Ref |
|---|---|---|
| Replay recorded state with chosen sensors | `HDF5PlaybackWrapper.create_from_hdf5(..., include_contacts=True, robot_sensor_config, external_sensors_config)`, `playback_episode(post_state_update_callback=...)` | S61–S63 |
| Ground-truth label (evaluator-identical) | `omnigibson.utils.bddl_utils.evaluate_bddl_predicate(PredClass, objA, objB)` or `objA.states[State].get_value(objB)` | S4, S5 |
| Goal atoms and instance mapping | `env.task.compiled_task.goal_conditions`, `ground_goal_state_options`, `env.task.object_scope` | S3, S6 |
| Margins | `obj.states[AABB].get_value()`; `Touching`; `Adjacency` VALUES (3.9.3) or `VerticalAdjacency`/`HorizontalAdjacency` (3.9.2); `joint.get_state()`, `joint.lower_limit/upper_limit` | S12, S13, S15, S51 |
| Container volumes | `link.is_meta_link`, `link.meta_link_type ∈ {fillable, openfillable}`, `link.check_points_in_volume` | S20, S22 |
| Visibility | `VisionSensor` modalities `seg_instance_id`, `bbox_2d_loose`/`bbox_2d_tight` | S65 |
| Weak temporal anchors | LeRobot skill annotations (*place in/on*, *open/close door/drawer/lid*, ...) | `docs/challenge/dataset.md` |
