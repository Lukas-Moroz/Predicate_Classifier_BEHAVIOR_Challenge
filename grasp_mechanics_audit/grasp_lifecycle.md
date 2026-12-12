# Assisted-grasp lifecycle (source-verified)

All line numbers refer to the repo checkout `c26ec0574` (OmniGibson 3.9.2 line). The grasp code is identical in
`og/src` (used for the pi0.5 runs) and in the image's built-in `/behavior-src` (3.9.3). The only difference is a
`self._controllers is not None` guard at `robot.py:986` in the image; see `evidence/cross_tree_hashes.txt`.

Tags: **[src]** verified in current source · **[hist]** verified in git history · **[hyp]** needs a simulator test.

## 1. Where and how often the logic runs [src]

- `Robot.post_step()` (`robots/robot.py:822-833`) calls `_handle_assisted_grasping()` when control is enabled,
  `grasping_mode != "physical"` and `disable_grasp_handling` is false.
- `post_step` is called in the **pre-physics callback**, once per physics substep, after `ControllerView.step_all()`
  (`simulator.py:1418-1436`).
- Both teleop and eval run at 30 Hz action and 120 Hz physics (`og_teleop_utils.py:1361-1363`,
  `eval_utils.py:200-202`). The handler therefore runs **4 times per env step**, and all windows are counted in
  physics time (`og.sim.get_physics_dt()`).
- With `include_robot_control=False` (the replay setting), `post_step` returns early and no grasp is created or
  released. Only `load_state` changes grasps.

## 2. Exact creation conditions [src]

For each arm, in this order (`robot.py:835-897`, `3130-3204`, `3497-3613`):

1. **"Applying grasp."** The gripper *control* (the finger position target, not the raw command) is below the
   upper joint limit for **any** finger: `th.any(control < joint_upper_limits)` (`robot.py:851-856`).
   - R1Pro fingers are prismatic, 0 (closed) to 0.05 m (open) (R1Pro URDF in `omnigibson-robot-assets`).
   - The eval/teleop gripper is `MultiFingerGripperController`, `mode: smooth`, position motor
     (`eval/r1pro.yaml:47-56`, default motor at `robot.py:3443`). Smooth mode maps the 1-D command in [-1, 1]
     linearly to a finger target in [0, 0.05], the same for both fingers (`multi_finger_gripper_controller.py:162-175`,
     `233-238`).
   - ⇒ **Any command below +1.0 counts as "applying grasp".** A command of +0.95 gives a 0.0475 m target and still
     counts.
2. **Candidate object.** A candidate must satisfy both of these (`_calculate_in_hand_object`, `robot.py:3146-3151`):
   - it is in finger contact, from `RigidContactAPI` (`_find_gripper_contacts`, `robot.py:2003-2045`);
   - it is hit by a ray between the finger AG start and end points (`_find_gripper_raycast_collisions`,
     `robot.py:3206-3266`).

   Among such candidates, only registered objects whose link is a `RigidDynamicPrim` are kept. The link **closest
   to the EEF origin** is chosen (`robot.py:3157-3177`).
3. **Two-finger rule.** Both finger links must touch *that* link (`robot.py:3183-3191`). In `sticky` mode, one
   finger is enough.
4. **Dwell window.** Steps 1–3 must hold on consecutive physics substeps for `GRASP_WINDOW = 0.3 s`. That is 36
   physics substeps, or **9 env steps** (`robot.py:81`, `870-895`).
   - A single substep with no candidate resets the counter (`robot.py:874-876`).
   - The candidate may *change* during the window: only "some candidate exists" is required. The grasp is made on
     the candidate found at the last substep.
5. **Mass / joint type.** The grasp is refused if the link's mass exceeds 10 kg, unless it is a non-root link of a
   fixed-base object such as a handle (`robot.py:76`, `2577-2582`). The joint is a `FixedJoint`, or a
   `SphericalJoint` if any joint upstream of the link is non-fixed, i.e. an articulated part (`robot.py:2584-2590`).
6. **Contact point.** A finger contact position must be readable from the robot's own rigid-contact view
   (`robot.py:3517-3520`, `1332-1365`).
   - The view's rows contain **dynamic** rigid bodies only; kinematic and static bodies are excluded
     (`robot.py:1296-1330`).
   - If no contact position is found, `_maybe_establish_grasp` returns without a grasp, and the window starts over.
7. **Joint creation.** The joint is created at the *current* relative pose of the hand and the object. The object
   is not snapped into the hand (`robot.py:3525-3569`).
   - Joint path: `<eef_link>/ag_constraint`, `exclude_from_articulation=True` (`robot.py:3592-3609`).
   - No collision filtering is added between the fingers and the held object, so the fingers keep pushing on it.

## 3. Exact release conditions [src]

Release happens in only five ways:

| Path | Trigger | Where |
|---|---|---|
| Commanded open | `applying_grasp` becomes false. With smooth/position control, **every** finger target must equal the upper limit, i.e. the command must clip to exactly **+1.0**. | `robot.py:864-869` |
| **No control yet (controller reload)** | `control is None` → `applying_grasp = False` → release. This happens right after `robot.reload_controllers(...)`, before the new controller has produced a control. HG-DAgger hit it at every take-over ("trash can dropped") and works around it by setting `_disable_grasp_handling=True` for 2 steps. | `robot.py:846-848`; workaround in `BEHAVIOR-1K-lukas-dagger-testing/challenge_experiments/quest_teleop/intervention.py:359-371` |
| Release window | After the joint is deleted, `_ag_obj_in_hand` stays set for `RELEASE_WINDOW = 1/30 s` (4 substeps, under one env step). During that window `is_grasping` already returns FALSE. | `robot.py:82`, `2047-2063`, `3270-3286`, `1981-1985` |
| State load | `load_state` with a different or absent grasp → `release_grasp_immediately` | `robot.py:1105-1121` |
| Explicit API | `release_grasp_immediately(arm)`. Called by `GraspTask` reset and symbolic primitives, **not** by the challenge evaluator. | `robot.py:2065-2075`; `tasks/grasp_task.py:80`; `symbolic_semantic_action_primitives.py:201` |
| Object removed (e.g. by a transition rule) | No handler references `_ag_obj_in_hand` on removal | **[hyp]**: behaviour unknown (dangling joint or stale reference) |

## 4. Can the joint break under force or torque?

**No. [src + hist]**
- `create_joint` sets `physics:breakForce` / `breakTorque` only when the arguments are not `None`
  (`usd_utils.py:198-201`). `_create_assisted_grasp_joint` never passes them (`robot.py:3592-3604`). The USD
  physics default for both is +∞.
- In v3.7.0 and v3.7.2 the break-force line exists but is **commented out**:
  `# joint_prim.GetAttribute("physics:breakForce").Set(max_force)` (`evidence/mechanism_history.txt`).
- `m.CONSTRAINT_VIOLATION_THRESHOLD = 0.1` (`robot.py:80`) is defined but **never read** in any version inspected.
  Nothing releases a grasp because the object drifted from the hand (`evidence/negative_evidence_grep.txt`).
- **[hyp]** Under heavy load, e.g. the held object jammed against furniture, the iterative PhysX solver may let the
  joint *stretch* (the object lags the hand) without breaking. `is_grasping` would stay TRUE. This needs a
  simulator test; nothing in the code would detect it.

**Consequence:** in simulation, "slip" and "drop" under load do not occur as attachment events. Once attached, the
object stays in the hand until the gripper command reaches +1.0, or until a state load or an explicit API call.

## 5. Can an object detach without the gripper opening?

Only through the non-command paths in §3:
- `load_state`;
- the explicit API;
- **a controller reload**, which detaches an object even though the fingers stay closed;
- object removal (unverified).

None of these occur in an unmodified eval rollout. Any recovery wrapper that swaps controllers (e.g. to IK) *will*
trigger the reload path unless it uses the 2-step guard. The converse matters more in practice:

- **Fingers can open without detaching.** Any command in (−1, +1) keeps the joint, even with the fingers almost
  fully open (target up to 0.05·(1+c)/2). So the object can appear to "float" next to open fingers. **[src]** for
  the mechanism; **[hyp]** for how often continuous policies output gripper values just below 1.
- The pi0.5 B1K wrapper passes the model's continuous gripper output through without binarizing it
  (`og/pi05/openpi-comet-b1k/src/openpi/shared/eval_b1k_wrapper.py:307-313`, `policies/b1k_policy.py:174-179`).

## 6. Do the two arms differ? [src]

No. All state is a per-arm dict (`_ag_obj_in_hand`, `_ag_obj_constraints`, `_ag_grasp_counter`,
`_ag_release_counter`; `robot.py:243-249`), and the loop is identical for `left` and `right`.
- The two arms can hold different objects at once.
- Nothing prevents both arms from attaching to the same object. This is how hand-over works.
- Each arm releases independently.

## 7. Teleoperation vs challenge evaluation

| Aspect | Teleop (JoyLo) | Eval | Status |
|---|---|---|---|
| `grasping_mode` | assisted (`og_teleop_utils.py:1575`) | assisted (`eval/r1pro.yaml:29`) | same [src] |
| Frequencies | 30 / 120 Hz | 30 / 120 Hz | same [src] |
| Gripper controller | smooth, position (`og_teleop_cfg.py:258-267`) | smooth, position | same [src] |
| **Gripper command** | **Strictly ±1.** A trigger toggles it, with 0.5 s debounce (`og_robot.py:204-207`, `936-944`). | **Continuous** policy output in [−1, 1] | **differs** [src] |
| CCD on task-relevant objects | enabled (`og_robot.py:239-247`) | not set anywhere in `eval/` | **differs** [src]; effect on contacts during closing is [hyp] |
| Extra finger friction | `APPLY_EXTRA_GRIP = False` (`og_teleop_cfg.py:74`) | none | same [src] |
| Base link mass | 250 kg (`og_robot.py:255`) | 250 kg (`evaluator.py:53`, `224`) | same [src] |
| Grasp-handling code version | the demo's recording SHA | current tree | **differs for older demos**, see §8 |

## 8. Mechanism history (relevant to older demonstrations) [hist]

The dwell window, its time unit, and finger freezing all changed. The handler runs once per physics substep in
every version checked (v3.7.0 and v3.7.2 call `obj.step()` from `_on_pre_physics_step`).

| Code | `GRASP_WINDOW` | Unit of one count | Effective dwell at 120 Hz | Fingers frozen while held? |
|---|---|---|---|---|
| v3.7.0 (2025-09-02) | 3.0 | `sim_step_dt` (1/30 s) | 90 substeps ≈ **0.75 s** | **yes** |
| v3.7.2 release branch (`c0fb8de66`, 2025-11-24) | 1/30 | `physics_dt` | 4 substeps ≈ **0.03 s** | **yes** |
| main, 2025-11-27 → 2026-04-08 | 3.0 | `sim_step_dt` | ≈ 0.75 s | yes until `f5d0017b6` (2026-02-25), then no |
| `2376d97df` (2026-04-09) | 0.7 | `physics_dt` | 0.7 s | no |
| `8786848d4` (2026-04-10) → v3.9.0+ | 0.3 | `physics_dt` | **0.3 s** | no |

- **"Frozen"** means that before `f5d0017b6`, `_ag_freeze_gripper[arm]` overwrote the finger targets with the
  finger positions recorded at the moment of attachment (`git show f5d0017b6^:…/robot.py`, lines ~880-888). While
  held, finger qpos was then fixed whatever the command.
- **Implication for label extraction (complements Codex's inventory; not duplicated there):**
  - The finger-qpos signature of "holding" depends on the recording version.
  - A replay under current code reproduces neither the old dwell timing nor the freezing.
  - Use the recording SHA to choose the rule.
