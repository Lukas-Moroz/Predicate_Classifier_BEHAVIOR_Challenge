# Brief audit: `grasped(robot, A)` as the fourth predicate

**Question.** Should `grasped(robot, A)` replace `nextto` as the fourth primary predicate? Can its
ground-truth labels and visual observations actually be used?

**Method.** Static source reading only, as in the main audit. OmniGibson was not launched and no data was
generated.

**Evidence labels**, as in `README.md`:

| Label | Meaning |
|---|---|
| **[code]** | Verified in source. `[G#]` refers to the table at the end. |
| **[data]** | Verified in local files. |
| **[analysis]** | Reasoned, not measured. |
| **[rec]** | Recommendation. |
| **[unverified]** | Could not be checked without the simulator or the raw data. |

## Bottom line

1. **A simulator ground-truth grasp state exists, and it is unambiguous for the challenge setup** [code].
   - The teleop demos and the challenge evaluator both run the R1Pro in **assisted** grasping mode
     [G5].
   - In that mode, "grasped" is a discrete physics **constraint** (a fixed or spherical joint) between the
     gripper and one object link, stored per arm in `robot._ag_obj_in_hand[arm]` [G6–G8].
   - It is not inferred from contact or from finger positions after the fact.
2. **Labels from replay work only if the raw recordings contain the grasp state. This is the main risk**
   [code + unverified].
   - The grasp constraint was added to the flat serialized state on **2026-04-19** (PR #2119, first in
     v3.9.0) [G10].
   - Recordings made before then carry no grasp information. A replay of them would show *no* grasps.
   - The first 50 challenge tasks follow the 2025 challenge task descriptions, so some demos may predate the
     change [data].
   - Fallbacks exist (§5) but need validation.
3. **Proprioception already answers "is the hand holding *something*?"** [code + analysis].
   - The challenge proprioception includes finger positions and velocities, and the gripper action is
     recorded. It has no grasp flag and no object identity [G11].
   - So the learned part of `grasped` is mostly **identity** (is it the *right* object?) and **slip or
     drop** detection, not grasp detection itself.
4. **Failed grasps are rare in the main demo trajectories, but rolled-back attempts may be saved alongside
   them** [code + data].
   - Operators were told to roll back after empty or failed grasps, and rollbacks cut those steps from the
     trajectory [G12].
   - The teleop tool also saves the cut segments under a `rollbacks` group in the HDF5 [G13]. Whether the
     released raw data kept them is **[unverified]**.
5. **Verdict [rec]: adopting `grasped` as the fourth predicate is reasonable as an *action-outcome*
   checkpoint, with two conditions.**
   - First confirm that the raw HDF5 files contain the grasp block (§6, check 1).
   - Report a proprioception-only baseline, so any gain from vision is visible.
   - Keep `nextto` as the exploratory predicate, as proposed.

## 1. Is there a simulator ground-truth grasp state? [code]

**Yes, two of them**:

| API | What it returns | Notes |
|---|---|---|
| `robot.is_grasping(arm, candidate_obj=None)` | `IsGraspingState` TRUE / FALSE / UNKNOWN | Per arm. In assisted/sticky mode: TRUE iff `_ag_obj_in_hand[arm]` is set (equal to `candidate_obj` if given) and no release is in progress [G7]. |
| `robot.states[IsGrasping].get_value(obj)` | bool | Object state on robots only (the "robot" ability) [G3]. True if *any* arm's `_ag_obj_in_hand` is `obj`. It ignores the release window, and its code notes that it does not work for physical grasping [G2]. |

**BDDL side.**
- `grasped` is a domain predicate, `(grasped ?obj1 ?obj2)`, with a class `bddl.predicates.Grasped`
  [G1].
- It is used by **no** activity definition in `bddl3/bddl/activity_definitions` [data].
- OmniGibson does **not** map it: `PREDICATE_TO_STATE` has no `Grasped` entry, so
  `evaluate_bddl_predicate(Grasped, …)` would raise `KeyError` [G4].
- Labels must therefore be computed through one of the robot APIs above, not through the BDDL evaluator.
- The BDDL robot instance `agent.n.01_1` maps to the robot through the task's `inst_to_name` [data].

## 2. What mechanism decides it? [code]

It depends on `grasping_mode` [G5]:

| Mode | Used by | Grasp state is… |
|---|---|---|
| `assisted` | JoyLo teleop (`og_teleop_utils.py:1575`), challenge eval (`eval/r1pro.yaml:29`) | A **constraint joint** created by `_establish_grasp`. Conditions: (i) the gripper command is anything short of fully open; (ii) both fingers touch the object; (iii) a ray cast between the fingers hits it; (iv) the closest such candidate is chosen [G6, G8]. Released when the command returns to fully open (release window 1/30 s). |
| `sticky` | primitives configs | Same, but one finger contact is enough |
| `physical` | `configs/r1pro_behavior.yaml` (generic) | No constraint. Inferred from the gripper controller: commanded to move but fingers stalled (velocity < 0.02). The position condition is an OR, so it is almost always satisfied. Optionally confirmed by finger contact with the candidate [G7, G9]. |

**Details that matter for labels:**
- **Heavy objects.** An object's base link heavier than **10 kg** cannot be assisted-grasped. Non-base
  links of fixed-base objects can be, whatever their mass (`ASSIST_GRASP_MASS_THRESHOLD`) [G8].
- **Handles.** Grasping a **door or drawer handle** sets `_ag_obj_in_hand = <the fridge/cabinet>`, joined
  with a `SphericalJoint`. So `grasped(robot, fridge)` is True while the robot opens it.
  - **[rec]** Separate "object pickups" (FixedJoint on a movable object) from "articulation grasps" in the
    labels. The joint type and the target link are both in the serialized grasp block [G10].
- **Two arms.** The R1Pro has two arms, so the label is per arm. Hand-over appears among the annotated
  skills.

## 3. Can it be inferred from RGB and depth? [analysis]

- **Wrist cameras (480²) are the natural view.** A held object sits between the fingers and fills much of
  the frame. In the head view, small held objects are often hidden by the gripper.
- **A single frame is usually enough** for a clear hold. The ambiguous cases are:
  - fingers closed *near* the object but no constraint (a failed grasp);
  - an object pinned between a finger and the table;
  - a handle grasp where the visible "object" is a large piece of furniture.
- **Two or more frames resolve most ambiguity.** While a grasp holds, the object moves with the
  end-effector, so their relative pose stays fixed; when it slips or drops, it does not. This is cheap to
  observe and hard to fake.
- **Depth** helps to confirm that the object lies between the fingers, rather than behind them in the image.
- **Simulator truth and visual truth match better than for `nextto`.** For `nextto`, a 3 cm decision
  boundary is defined on world-axis boxes. For `grasped`, the decision variable (a rigid attachment) has a
  direct visual consequence (co-motion with the hand).

## 4. Does gripper proprioception make it easier? [code + analysis]

**Yes, substantially, for the object-agnostic part.**
- The challenge R1Pro proprioception (61-D) contains `gripper_{left,right}_qpos` (2 finger joints each) and
  `gripper_*_qvel`, but **no** grasp flag [G11].
- The robot's internal proprioception dict *does* contain `grasp_{arm}` (from `is_grasping`). It is not in
  the challenge set, and `replay_obs.py` writes only the challenge keys to LeRobot [G11]. The released
  LeRobot data therefore has no grasp flag.
- "Gripper commanded closed, but fingers stopped short of fully closed" is the same rule the
  physical-mode controller uses [G9]. It predicts "holding something" well, except for very thin objects,
  where the fingers end up almost closed.
- **What proprioception cannot say:** *which* object is held, and whether it is the task-relevant one.
  That is the real vision problem.
- **[rec]** Report three models:
  - (a) proprioception only;
  - (b) vision only;
  - (c) fused.

  If (a) is already near the ceiling for "holding something", the classifier's contribution should be
  framed as identity, wrong-object, and slip/drop detection.

## 5. Can successful and failed grasps be found in existing demos? [code + data + unverified]

| Source | Successful grasps | Failed grasps |
|---|---|---|
| Main trajectory (`data/demo_N/state`) | Plentiful: every *pick up from* or *hold* skill | **Rare by design.** "Empty/failed grasps are not allowed; … rollback to the previous checkpoint" (task-instances README, line 18). `rollback_to_checkpoint` deletes those steps from the trajectory [G12]. |
| Rollback segments (`data/demo_N/rollbacks/step_k-i`) | Some | **Likely the best natural source of failures.** JoyLo records them (`keep_checkpoint_rollback_data=True`), each step with full state [G13]. **[unverified]** whether the released 1.44 TB keeps these groups. No OmniGibson code replays them, so a custom per-step `load_state` loop would be needed. |
| Released LeRobot demos | Skill segments (*pick up from*, *hold*, *release*, *hand over*) as weak labels | None |
| Local pi0.5 eval outputs (`og/out`) | — | Video only, no state: **not usable** [data]. Future policy rollouts recorded with the HDF5 wrapper would be the richest source of real failures (not generated, per scope). |

**If the grasp block is missing from older recordings** (§6, check 1), the fallback labels would be:
1. **Kinematic co-motion.** During gripper-closed intervals, the object's pose relative to the end-effector
   stays constant (within tolerance) across frames, and the object is not supported by anything else.
2. **Replaying the assisted-grasp decision offline.** In a contact-enabled replay, evaluate the same rule
   at each frame: gripper control closing, two-finger contact, and the ray check [G8].

Both need validation against the post-2026-04 recordings, where the true constraint is available.

**Replay setting** [code]:
- Use `include_robot_control=False`, as in `replay_obs.py`. Then `post_step` skips assisted-grasp
  handling [G6], so the grasp restored by `load_state` is preserved as recorded.
- Read the label right after `load_state`, in the first `post_state_update_callback` call.

## 6. Checks before committing to `grasped` (proposed)

1. **Grasp block present.** Download one raw HDF5 per task batch (2025-era and 2026-era). Look for the
   sentinel `1e8 + 123456` (`_AG_MAGIC`) in the robot's state segment during *pick up from* skills. If it
   is absent, labels depend on the fallbacks in §5.
2. **Rollback groups present.** Check whether `data/demo_N/rollbacks` groups exist in the released files.
   Count them and their lengths.
3. **Label agreement.** On the post-2026-04 recordings, compare constraint labels with the co-motion labels.
   This calibrates the fallback.
4. **Proprioception baseline.** Measure how well finger position plus gripper command alone predicts "holding
   something", per arm.
5. **Pickup vs articulation.** Split grasps into object pickups and articulation grasps (handles) using
   joint type and target link.

## 7. Effect on the vocabulary [rec]

- **Goal coverage.** `{inside, ontop, open}` fully covers **47** tasks (Milestone 1).
  - `grasped` adds **no** BDDL goal coverage: no challenge goal uses it, and OmniGibson does not wire it.
  - It does add an intermediate checkpoint after every *pick up* in all 100 tasks, whatever their goal
    predicates.
- **Checkpoint semantics differ.**
  - `inside`/`ontop`/`open` are final-state goal literals that the BDDL tree can evaluate.
  - `grasped` is a transient precondition. The tracker would use it to recognise events ("picked A",
    "released A"), then expect a follow-up literal (`inside(A, B)` or `ontop(A, B)`).
  - This needs a phase or skill model: derived from demos and skill annotations, not from BDDL.
- **Agreement with the proposal.** The move is sound for checkpoint verification, for the reasons given:
  a direct visual consequence, and high relevance to failures.
- **Two caveats to carry into the decision:**
  - the recording-version risk (§6, check 1);
  - how much of the problem proprioception already solves (§4).

## Source references

All paths are in the repo checkout (3.9.2, `c26ec0574`). In the image tree (3.9.3), `robot.py` differs
elsewhere but `is_grasping` keeps the same line numbers. `multi_finger_gripper_controller.py` and
`robot_related_states.py` are byte-identical in both trees.

| ID | Claim | Location |
|---|---|---|
| G1 | `grasped` exists in the BDDL domain and as a predicate class | `bddl3/bddl/activity_definitions/domain_behavior-1k.bddl:29`; `bddl3/bddl/predicates.py` `Grasped` 226, token map 262 |
| G2 | `IsGrasping._get_value` = any arm's `_ag_obj_in_hand == obj`. Comment: "TODO: Make this work with non-assisted grasping". | `OmniGibson/omnigibson/object_states/robot_related_states.py` 18–21 |
| G3 | The "robot" ability provides `IsGrasping` and `ObjectsInFOVOfRobot` | `object_states/factory.py` 50 |
| G4 | No `Grasped` in `PREDICATE_TO_STATE`, so `evaluate_bddl_predicate` would raise `KeyError` | `utils/bddl_utils.py` 180–201, 224 |
| G5 | Grasping modes: assisted for teleop and eval, physical for the generic config | `robots/robot.py` `AG_MODES` 89–93, docstring 194–201; `joylo/gello/utils/og_teleop_utils.py:1575`; `OmniGibson/omnigibson/eval/r1pro.yaml:29`; `OmniGibson/omnigibson/configs/r1pro_behavior.yaml:49` |
| G6 | Assisted-grasp handling runs in `post_step` only when robot control is enabled; grasp/release on the closing command | `robots/robot.py` `post_step` 822–833, `_handle_assisted_grasping` 835–, `_release_grasp` 2047– |
| G7 | `is_grasping`: assisted/sticky mode uses `_ag_obj_in_hand` (FALSE during the release window); physical mode uses the controller heuristic plus finger contact | `robots/robot.py` 1957–2001 |
| G8 | Candidate selection (finger contacts ∩ gripper ray casts, closest object), 10 kg mass limit, Fixed vs Spherical joint, constraint creation | `robots/robot.py` macros 76–82, `_get_assisted_grasp_joint_type` 2564–2590, `_calculate_in_hand_object` 3130–, `_establish_grasp` 3525–3613 |
| G9 | Physical-mode heuristic: `POS_TOLERANCE` 0.002, `VEL_TOLERANCE` 0.02; stalled fingers under a move command → TRUE | `controllers/multi_finger_gripper_controller.py` 21–22, 270–330 |
| G10 | Grasp state in the dict state and in the flat serialized state: sentinel `_AG_MAGIC = 1e8+123456`, 17-float block (object uuid, link index, frames, joint type). Old recordings without the block load with no grasp. Added in commit `11959d0f7` (2026-04-19, #2119, first tag v3.9.0). | `robots/robot.py` 100–102, `_dump_state` 991–1015, `_load_state` 1017–, `serialize` 1123–1169, `deserialize` 1171–1210; `git log -S _AG_MAGIC` |
| G11 | Challenge proprioception has gripper qpos/qvel but no grasp flag; the internal proprioception has `grasp_{arm}`; the LeRobot replay uses the challenge keys | `eval/utils/eval_utils.py` `PROPRIOCEPTION_INDICES["R1Pro"]` 117–; `robots/robot.py` 1585–1586; `scripts/learning/replay_obs.py` 133 |
| G12 | Rollback deletes trajectory steps after the checkpoint | `envs/hdf5_data_wrapper.py` `rollback_to_checkpoint` 315–365; `og/data/2026-challenge-task-instances/README.md` 11, 18 |
| G13 | Rolled-back segments are optionally saved under `rollbacks/step_k-i`; JoyLo enables this | `envs/hdf5_data_wrapper.py` 225, 269, 350–360, 397–408; `joylo/gello/robots/og_robot.py:187` |
