# Source references

Every implementation claim in `README.md` is tagged with an ID such as **[S12]**. This file maps each ID to
exact source paths, functions, and line ranges.

## Code trees

| Tree | Location | Version | Role |
|---|---|---|---|
| **image** | `/behavior-src/` inside `/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif` (no bind mount) | OmniGibson `3.9.3` (`setup.py`) | The image's built-in source. Predicates are **tensorized** (Warp GPU kernels). |
| **repo** | `/root/koa_scratch/BEHAVIOR-1K-lukas-testing` @ `c26ec0574` (branch `lukas-predicate-classifier`) | OmniGibson `3.9.2` | Legacy per-pair Python implementation. |
| `og/src` | `/mnt/lustre/koa/scratch/lmoroz/og/src` | `3.9.0` in `setup.py` | Bind-mounted over `/behavior-src` by the existing pi0.5 workflow (`og/HANDOFF.md`). **Byte-identical to repo** for all 17 predicate-relevant files checked: `inside`, `on_top`, `next_to`, `open_state`, `adjacency`, `touching`, `aabb`, `contains`, `kinematics_mixin`, `object_state_base`, `factory`, `bddl_utils`, `behavior_task`, `geom_prim`, `sampling_utils`, `usd_utils`, `data_wrapper`. |

- **`bddl3/bddl`.** Identical between image and repo except `data_generation/sanity_check.py`, which is not
  on the evaluation path.
- **Hashes.** `evidence/source_snapshot_sha256.txt` holds the SHA-256 of every file cited below, in both
  trees. Regenerate it with `scripts/run_audit.sh`.
- **Paths.** Paths below are relative to the tree root, for example `OmniGibson/omnigibson/...`.
- **Line ranges.** A range covers the cited function or block. Single lines cite the decisive statement.

---

## 1. BDDL → OmniGibson evaluation pathway

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S1 | BDDL predicate classes are leaf expressions. `Predicate.evaluate` calls `evaluate_fn(type(self), *self.inputs)`, and quantifier-bound variables are resolved through the scope dict at compile time. | `bddl3/bddl/predicates.py` `Predicate.__init__` 52–73, `evaluate` 75–86 | same |
| S2 | Conjunction, quantifier, and negation evaluation (`all(...)`, `not child`). `HEAD.evaluate` wraps each top-level conjunct. `evaluate_state` returns `(all_satisfied, {"satisfied","unsatisfied"})` indexed by top-level conjunct. | `bddl3/bddl/condition_evaluation.py` `Universal.evaluate` 205–210, `Negation.evaluate` 508–514, `HEAD.evaluate` 637–641, `evaluate_state` 720–738 | same |
| S3 | `CompiledTask.check_goal(evaluate_fn)` evaluates `goal_conditions`. Ground goal options are enumerated for partial credit. | `bddl3/bddl/knowledge_base/models.py` `CompiledTask.__init__` 939–962, `check_goal` 964–975; `bddl3/bddl/activity.py` `get_goal_conditions` 134–152, `get_ground_goal_state_options` 155–184 | same |
| S4 | `PREDICATE_TO_STATE` maps `bddl.predicates.Inside/OnTop/NextTo/Open` to `object_states.Inside/OnTop/NextTo/Open`. | `OmniGibson/omnigibson/utils/bddl_utils.py` 180–201 | same lines 180–201 |
| S5 | `evaluate_bddl_predicate`: returns **False** if either object is `None` or not initialized. Otherwise returns `obj1.states[State].get_value(obj2)` (binary) or `obj.states[State].get_value()` (unary). | `bddl_utils.py` 207–236 | same 207–236 |
| S6 | `BehaviorTask._evaluate_predicate` maps BDDL instance names to sim objects through `object_scope(s)` and calls S5. `PredicateGoal` is built with `check_goal_fn = compiled_task.check_goal(...)`. | `OmniGibson/omnigibson/tasks/behavior_task.py` `_evaluate_predicate` 169–172 (adds `env_idx`), `_create_termination_conditions` 205–219 | `behavior_task.py` `_evaluate_predicate` 167–170, `_create_termination_conditions` 172–180 |
| S7 | `PredicateGoal._step` re-checks the goal on every env step. | `OmniGibson/omnigibson/termination_conditions/predicate_goal.py` `_step` 38–44 | `predicate_goal.py` `_step` 32–35 |
| S8 | Q-score: the max over ground options of (#literals false at reset and true at episode end) / option length. It is 1.0 on success. | `get_goal_option_satisfaction` 174–203 (image only) | `OmniGibson/omnigibson/metrics/task_metric.py` `reset` 18–25, `_compute_episode_metrics` 31–46 |
| S9 | Wildcard instances (`cabinet.n.01_*`) are allowed only in `:objects`/`:init`, never in goals, and expand to all matching room objects. | `bddl3/bddl/wildcard.py` module docstring 1–11, `expand_wildcards` 16–55 | same |
| S10 | Authoring-time applicability rules:<br>• `inside` needs a `fillable` 2nd argument.<br>• `ontop` needs a rigid/soft 2nd argument.<br>• `nextto` needs two non-substances.<br>• `open` needs `rigidBody` + `openable`. | `bddl3/bddl/bddl_verification.py` open 338–344, ontop 396–400, nextto 401–404, inside 414–419 | same |

## 2. Shared primitives

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S11 | `Inside`, `NextTo`, `OnTop`, `Touching`, `Under`, `Covered` are **default states on every object**. `Open` comes only from the `openable` ability. | `OmniGibson/omnigibson/object_states/factory.py` `_ABILITY_DEPENDENCIES["openable"]` 64, `_DEFAULT_STATE_SET` 111–120 | `factory.py` 64, 74–83 |
| S12 | **AABB** = world-frame axis-aligned box of the object's **collision-mesh** vertices, over all links. Cloth AABB is disabled in 3.9.3. | `object_states/aabb.py` class doc 26–38, `_update_values` 114–129 (`RigidBodyViewAPI.get_aabb` 127; per-link `wp.Mesh` from `collision_mesh_cpu_data`: `utils/usd_utils.py` 612–636, 773, 813, `get_aabb` 925) | `object_states/aabb.py` 4–6 → `prims/entity_prim.py` `aabb` 1393–1403 (`collision_points_world`) |
| S13 | **Touching** = a nonzero PhysX contact impulse between any link of A and any link of B at the most recent awake physics step (`current_only=True`). Sleeping pairs keep their last awake value. There is no force or distance threshold beyond `impulse != 0`. | `object_states/touching.py` kernels 35–78, `_update_values` 181–230 (`current_only=True` 199), cloth fallback 232–244; `utils/usd_utils.py` `_body_awake_at_step` 127–185, `_update_contact_matrices_kernel` 189–257, `RigidContactAPIImpl` 1117, `get_contact_matrix_wp` 1901 | `object_states/touching.py` `_check_rigid_contact` 9–22 (**returns False if both objects are kinematic-only**, 11–12), `_get_value` 29–38; `utils/usd_utils.py` `add_contacts_from_physics_step` 440–469 (`get_contact_force_matrix` 452), `update_contact_cache` 471–567 (sleep handling 500–549), `is_in_contact` 683–718 |
| S14 | `kinematic_only` = `fixed_base` AND 0 articulated joints AND (unit scale OR no fixed joints) AND no attachment. | `utils/usd_utils.py` `compute_kinematic_only` 3836–3859 | `utils/usd_utils.py` 2690–2713; `prims/entity_prim.py` `kinematic_only` 1369–1377 |
| S15 | **Adjacency rays**:<br>• origin = A's AABB center (3.9.3, all 18 directions; repo horizontal rays). The repo's *vertical* rays start at A's own surface, found by a pre-shot ray.<br>• max distance 5 m (vertical and horizontal).<br>• every hit along the ray counts (`anyhit` / `only_closest=False`), so **intermediate objects do not occlude**. Self links are ignored.<br>• directions: ±Z plus 16 horizontal directions 22.5° apart. | `object_states/adjacency.py` macros 16–21, axis layout 26–47, `_adjacency_ray_cast_kernel` 51–105 (origin 94, `mesh_query_ray_anyhit` 104, self-skip 83–85), `_build_adjacency_axis_tables` 121–143, `is_compatible` (no cloth) 186–195, `_update_values` 261–309 | `object_states/adjacency.py` macros 14–20 (`HORIZONTAL_AXIS_COUNT=5`: 20 rays, 16 unique), `get_equidistant_coordinate_planes` 31–61, `compute_adjacencies` 64–157 (surface pre-shot 97–126, `raytest_batch(... only_closest=False ...)` 133–135), `VerticalAdjacency` 160–173 (`use_aabb_center=False` 169), `HorizontalAdjacency` 184–216 (`use_aabb_center=True` 209) |
| S16 | Legacy raycasts are PhysX scene queries (`og.sim.psqi`). They only hit collision-enabled shapes. | — | `utils/sampling_utils.py` `raytest_batch` 240–289; `raytest` → `og.sim.psqi.raycast_closest` 337 (closest-only) or `og.sim.psqi.raycast_all` 369 (all hits, used by Adjacency) |
| S17 | State value caching: a cached value is reused while the pose/joints of self and args are unchanged. Objects that are **asleep** are assumed unchanged. | `object_states/kinematics_mixin.py` `_cache_is_valid` 35–52; `object_states/object_state_base.py` `get_value` 309–330 | same files and lines |
| S18 | Tensorized (3.9.3) values are recomputed for all pairs every sim step and read from a pinned CPU mirror, with a lazy refresh when caches are dirty. A pair whose object is absent from the state's index **raises KeyError**. Pairwise values are not serialized. | `object_states/tensorized_state.py` `caches_dirty` 73–84, `maybe_refresh_caches` 93–101, `get_value` 114–116, `global_update` 139–158; `object_states/tensorized_relative_state.py` `_get_value` 154–162, no persistence 181–195 | n/a (per-call computation) |
| S19 | Object metadata at runtime comes from the USD prim's custom data (`get_custom_data()["metadata"]`), **not** from `misc/metadata.json`. | `objects/dataset_object.py` `metadata` (same function) | `objects/dataset_object.py` `metadata` 411–418 |

## 3. `inside(A, B)`

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S20 | Container volume = visual meshes of B's meta-links of type `fillable` or `openfillable`. | `object_states/contains.py` `CONTAINER_META_LINK_TYPES` 14; `inside.py` meta-link loop 333–347 | `contains.py` 14; `inside.py` 259–261 |
| S21 | Truth rule, stage 1: A's AABB center lies inside B's whole-object AABB (inclusive bounds). | `object_states/inside.py` `_inside_aabb_prefilter_kernel` 85–116 | `object_states/inside.py` `_get_value` 244–253 |
| S22 | Truth rule, stage 2: that **single point** (A's AABB center) lies inside the **convex hull** of at least one container mesh.<br>• 3.9.3: halfspace test `dot(p − c_f, n_f) < 0` for all hull faces.<br>• 3.9.2: Delaunay `find_simplex ≥ 0`. | `inside.py` hull construction 350–364 (`delaunay_triangulation.convex_hull` 352), `_inside_halfspace_test_kernel` 120–166 (test 165), `_inside_mesh_reduce_kernel` 170–201, `_update_values` 432–512 | `inside.py` 255–263 (`points = inner_object_pos.reshape(1,3)` 257, TODO "Consider using the collision boundary points" 255–256); `prims/rigid_prim.py` `check_points_in_volume` 627–643; `prims/geom_prim.py` `check_local_points_in_volume` 210–212 |
| S23 | 3.9.3 skips primitive-typed (Sphere/Cube/Cylinder/Cone) container meshes. 3.9.2 supports them. | `inside.py` 54–56, 347 | `prims/geom_prim.py` 210–233 |
| S24 | B is cloth → `ValueError`. No door/joint state is consulted by the getter. | `inside.py` `_get_value` 514–518 | `inside.py` 240–242 |
| S25 | Setter (`set_value(True)` only): samples a pose in the fillable volume and rejects it if the container moved more than 5 cm / 10° or a container joint moved more than 1 cm / 1°. These thresholds are **sampling-only**. | `inside.py` macros 27–30, `_set_value` 520–723 | `inside.py` 22–25, `_set_value` 35–238 |
| S26 | Authoring guide: fillable volumes are attached to the link they move with (the base link for door cabinets, each drawer link for drawers). "Open" fillable volumes (bookcases, shelves) may over-approximate. A volume may end slightly above or below the cavity top. | `asset_pipeline/guide/fillable.md` 7–18, 39 (repo; documentation, not code) | same |

## 4. `ontop(A, B)`

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S30 | Truth rule: `Touching(A,B)` AND B hit by A's downward ray AND B **not** hit by A's upward ray. | `object_states/on_top.py` comment 18–22, `_on_top_kernel` 26–54 (rule 47–54) | `object_states/on_top.py` `_get_value` 43–52 |
| S31 | Missing upstream state → False. B cloth → `ValueError`. | `on_top.py` 39–45, 127–131 | `on_top.py` 44–45 |
| S32 | Setter uses `sample_kinematics("onTop")` (ray-cast placement, `z_offset=0.05`, 10 attempts) and then re-checks the getter. | `on_top.py` `_set_value` 133–155 | `on_top.py` 19–41; `utils/object_state_utils.py` macros 21–22, `sample_kinematics` 196–201 |

## 5. `nextto(A, B)`

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S40 | `gap` = Euclidean norm of per-axis AABB separations, `max(0, max(lo_A,lo_B) − min(hi_A,hi_B))` over x, y, z. | `object_states/next_to.py` `_next_to_kernel` 56–60 | `object_states/next_to.py` 28–33 |
| S41 | `threshold = mean_xyz(dims_A + dims_B) / 6`, which equals `(Σdims_A + Σdims_B) / 18`. False if `gap > threshold`. | `next_to.py` `_DISTANCE_RATIO` 13–17, kernel 62–75 | `next_to.py` 34–40 |
| S42 | Then True iff any of the 16 horizontal rays from A's AABB center hits B, **or** any from B's center hits A (symmetric). | `next_to.py` 77–86 | `next_to.py` 42–58 |
| S43 | Missing AABB/Adjacency index → False. | `next_to.py` 34–40 | (asserts `AABB` present) 20–21 |

## 6. `open(A)`

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S50 | `JOINT_THRESHOLD_BY_TYPE = {revolute: 0.05, prismatic: 0.05}`: one fraction for all categories. | `object_states/open_state.py` 59–62 | `open_state.py` 19–22 |
| S51 | Per joint: `closed_end` = lower limit if direction = +1, else upper. `threshold = 0.95·closed_end + 0.05·open_end`. | `open_state.py` `_compute_joint_threshold` 69–91 | `open_state.py` 29–51 |
| S52 | Relevant joints = metadata `openable_joint_ids` (with optional per-joint direction) and `openable_both_sides`. **If metadata is absent or empty → all joints, direction +1.** | `open_state.py` `_get_relevant_joints` 94–138 (defaults 109–121) | `open_state.py` 71–115 (defaults 86–98) |
| S53 | Open iff **any** relevant joint is strictly past its threshold toward `open_end`. Both-sides objects must be open from both sides. | `open_state.py` `_open_update_kernel` 20–50 | `open_state.py` `_is_in_range` 54–67, `_get_value` 172–201 |
| S54 | Open exists only for objects with ≥1 non-fixed joint. The legacy version asserts relevant joints are non-empty at init. | `open_state.py` `is_compatible` 177–188 | `open_state.py` `_initialize` 125–131 |
| S55 | Open is not serialized (joint positions are). The setter samples joint positions in `[threshold, open_end]` or `[threshold, closed_end]`. | `open_state.py` `_set_value` 323–385, `_load_state` 390–391 | `open_state.py` `_set_value` 203– |

## 7. Data and observation APIs relevant to label extraction

| ID | Claim | image (3.9.3) | repo (3.9.2) |
|---|---|---|---|
| S60 | HDF5 collection stores the **full serialized sim state** at every step (`og.sim.dump_state(serialized=True)`). | `envs/hdf5_data_wrapper.py` (same functions) | `envs/hdf5_data_wrapper.py` 490–498, 530–539 |
| S61 | `DataPlaybackWrapper.create_from_hdf5(..., robot_sensor_config, external_sensors_config, include_contacts=True)` re-creates the env with arbitrary sensors and modalities. | `envs/data_wrapper.py` `create_from_hdf5` (VISUAL_ONLY 462) | `envs/data_wrapper.py` `create_from_hdf5` 288–467 (sensor overrides 428–439) |
| S62 | `include_contacts=False` sets `gm.VISUAL_ONLY = True` (all objects visual-only, collisions disabled). `include_contacts=True` sets action, physics, and render frequency to 1000 Hz. | `data_wrapper.py` 462 | `data_wrapper.py` 377–385; `prims/rigid_prim.py` `visual_only` 130, `disable_collisions` 265–271 |
| S63 | `playback_episode`, for each recorded step: `load_state(s)` → `post_state_update_callback()` → `env.step(a)` → callback. Transitions are replayed manually. | `data_wrapper.py` `playback_episode` 706–, `load_state` 817 | `data_wrapper.py` `playback_episode` 619–800 (per-step load 729, callback 731/746, step 744) |
| S64 | The official observation replay script uses `include_contacts=False` and modalities `proprio`, `rgb`, `depth_linear`. | `OmniGibson/scripts/learning/replay_obs.py` (identical) | `scripts/learning/replay_obs.py` `replay_hdf5_file` 69–197 (98, 134–135) |
| S65 | `VisionSensor` modalities include `seg_instance`, `seg_instance_id`, `bbox_2d_tight`, `bbox_2d_loose` (with occlusion ratio), and `bbox_3d`. | `sensors/vision_sensor.py` (same) | `sensors/vision_sensor.py` `ALL_MODALITIES` 62–75, semantic deps 174, bbox spaces 926–969 |
| S66 | `ObjectsInFOVOfRobot` = objects with ≥1 `seg_instance` pixel in any robot camera. There is no visible-fraction threshold. | `object_states/robot_related_states.py` 49–72 | same |

## 8. Static data sources used by `scripts/audit_goal_objects.py`

| Source | Used for |
|---|---|
| `docs/challenge/task_data.json` (repo) | The 100 task IDs and scene models. |
| `bddl3/bddl/activity_definitions/<task>/problem0.bddl` (repo) | Goal compilation via `bddl.activity`, after wildcard expansion. |
| `og/data/2026-challenge-task-instances/scenes/<scene>/json/<scene>_task_<task>_0_0_template.json` | `metadata.task.inst_to_name` (BDDL instance → sim object) and `objects_info.init_info` (category, model, scale, `fixed_base`). |
| `bddl3/bddl/generated_data/object_inventory.json` (repo) | `meta_links[<category>-<model>]`: which models own `fillable` / `openfillable` volumes, and a `joint` tag. |
| `og/data/behavior-1k-assets/objects/<cat>/<model>/misc/metadata.json` (assets `VERSION` 3.9.0) | `openable_joint_ids`, `openable_both_sides`, `bbox_size`, `link_tags`. Proxy only: see S19. |
| `docs/challenge/dataset.md`, `docs/challenge/evaluation.md` (repo) | Released modalities (RGB + `depth_linear`, 720² head and 480² wrist cameras), skill annotations, and the raw HDF5 replay dataset. The challenge track forbids ground-truth segmentation and object state at evaluation time. |
