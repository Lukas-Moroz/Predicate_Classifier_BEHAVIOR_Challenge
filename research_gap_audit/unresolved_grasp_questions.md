# The four unresolved grasp questions

Tags as in `existing_vs_proposed.md`. Full source trace and version history:
`../grasp_mechanics_audit/grasp_lifecycle.md`. That trace is identical across the repo, `og/src` and image 3.9.3;
see `../grasp_mechanics_audit/evidence/cross_tree_hashes.txt`.

## Q1. Can the assisted-grasp joint break under force?

**No. [code]**
- **No break limits are set.** `create_joint` writes `physics:breakForce` / `breakTorque` only when the
  arguments are given (`OmniGibson/omnigibson/utils/usd_utils.py:198-201`). The assisted-grasp call never passes
  them (`OmniGibson/omnigibson/robots/robot.py:3592-3604`), so the USD default (+∞) applies.
- **Never set in earlier versions either.** In v3.7.0 and v3.7.2 the break-force line is commented out
  (`../grasp_mechanics_audit/evidence/mechanism_history.txt`).
- **No drift release.** `m.CONSTRAINT_VIOLATION_THRESHOLD` (`robot.py:80`) is defined but never read, so no code
  releases a grasp when the object drifts from the hand.
- **The only detach paths** are:
  - gripper command clipped to +1.0;
  - `load_state`;
  - an explicit `release_grasp_immediately`;
  - a controller reload (`control is None`, `robot.py:846-848`);
  - removal of the object (behaviour unknown, [hyp]).

**Implication for verification.**
- A slip or drop detector has nothing to detect under load. Every post-pick loss of attachment in a normal
  rollout is a *commanded* release.
- **[hyp]** The joint may *stretch* under solver load (object lagging the hand when jammed) while
  `is_grasping` stays TRUE. Test: with the object attached, drive the hand into a fixed obstacle and log the
  hand→object relative pose.

## Q2. Which proprioception dimensions are finger position and velocity?

**[code]** There are three layouts in play. Units are metres and m/s for each prismatic finger: 0 = closed, 0.05 = open.

| Layout | Used by | Left qpos | Left qvel | Right qpos | Right qvel | Finger effort |
|---|---|---|---|---|---|---|
| 2026 challenge proprio, 61-D | eval obs (`eval/r1pro.yaml:13-28`); 2026 LeRobot `observation.state` | **24:26** | **26:28** | **49:51** | **51:53** | not included |
| 2025 / openpi-comet, 256-D | pt50 / Comet input; `expand_sg_state_to_256.py` converts 61→256 | **193:195** | **195:197** | **232:234** | **234:236** | `joint_qeffort` 112:140, all 28 joints; fingers presumably 136:140 if DOF order = r1pro.yaml comment **[hyp]** |
| Model state, 23-D | `extract_state_from_proprio` (`openpi-comet-b1k/src/openpi/policies/b1k_policy.py:34-60`) | **width = q₁+q₂** at index 21 | — | **width** at index 22 | — | — |

Sources:
- 61-D layout: `OmniGibson/omnigibson/eval/utils/eval_utils.py:117-135`.
- 256-D layout: `git show v3.7.2:OmniGibson/omnigibson/learning/utils/eval_utils.py` lines 78-124, saved as
  `evidence/proprio_256_layout_v3.7.2.txt`.
- Internal proprio dict: `robot.py:1582-1587`.

What these dimensions can and cannot show (mechanism [code]; frequencies [hyp]):

- **Holding vs empty, current code (v3.9+, no finger freeze).**
  - Commanded closed, the fingers stall on the object at its contact width, and qvel → 0.
  - Empty, they reach the commanded target, which is 0 for a command of −1.
  - Robust feature: **tracking error per finger**, `qᵢ − targetᵢ`, where `target = 0.025·(c+1)` from the gripper
    command `c` (smooth mode, `multi_finger_gripper_controller.py:233-238`). Holding means both fingers sit
    above the target by more than δ while stalled.
  - A raw width threshold is ambiguous under *continuous* policy commands. An empty gripper commanded to c = 0
    stalls at a 5 cm width.
- **One-finger contact** shows as *asymmetric* errors: one finger is blocked, the other reaches the target. The
  61-D and 256-D layouts keep both fingers. **The 23-D model state sums them and loses this.**
- **What proprioception cannot see:**
  - identity (wrong object);
  - whether the object left its support;
  - the 0.3 s dwell: during these 9 env steps the fingers look "holding" but nothing is attached
    (`robot.py:81`, `870-895`);
  - refusals for objects over 10 kg or kinematic/static bodies, where the fingers stall but no joint is created;
  - very thin objects.

  All of these need the oracle or vision.
- **Recordings made before v3.9.0 differ.** Fingers were *frozen* at their attachment positions while held, so the
  holding signature in older demos is "qpos constant whatever the command". Any proprioceptive verifier fit on demos
  must be fit per code version (`grasp_lifecycle.md` §8).

## Q3. Can the existing action interface execute a targeted close/open?

**Yes, with no new controller. [code]**
- **Action layout.** The 23-D action is base velocity 0:3, torso 3:7, left arm 7:14, **left gripper 14**, right arm
  15:22, **right gripper 22** (`eval_utils.py:102-113`).
- **Controllers.**
  - Arms and torso: absolute joint-position `JointController` (`use_delta_commands: false`).
  - Grippers: smooth, position, command in [−1, 1] (`eval/r1pro.yaml:35-81`).
- **Close.** Set gripper = −1 and hold the arm dims at the *current* arm qpos. The 61-D proprio gives arm qpos at
  3:10 and 28:35, which are exactly the absolute targets.
- **Open.** The gripper must be **exactly +1.0** after clipping. Any value below +1 keeps the attachment, because
  `applying_grasp = any(control < 0.05)` (`robot.py:851-856`).
  - The pi0.5 wrapper does **not** binarise gripper outputs (`eval_b1k_wrapper.py:307-313`).
  - An override must write +1.0 itself.
  - **[hyp]** A cheap side-check: how often does the follower emit values in (0.9, 1.0) while "releasing"? Those
    are silent non-releases.
- **Back away.** Base dims 0:3 are robot-frame velocity; ±1 maps to ±0.75 m/s and ±1 rad/s (`r1pro.yaml`).
  `StarterSemanticActionPrimitives._move_base_backward` uses −0.2 for 5 steps
  (`starter_semantic_action_primitives.py:427-442`).
- **Cartesian nudge without a planner.**
  - `_compute_ik_qpos_batch_torch(q, J, ee_pos, ee_mat, goal_pos, goal_ori, lo, hi)`
    (`controllers/ik_controller.py:504-520`) is one damped differential-IK step.
  - Feed it `robot.get_relative_jacobian()` (`prims/entity_prim.py:1473`) and `robot.get_relative_eef_pose(arm)`
    (`robot.py:3056`), then send the result as absolute joint targets.
  - This avoids the controller swap and its grasp-drop trap.
- **After any override,** call `policy.reset()` so the stale 32-step chunk is not replayed
  (`eval_b1k_wrapper.py:94-96`).

## Q4. Minimum control sequence to retry a pickup from a restored failure snapshot

Counts are in env steps at 30 Hz (4 physics substeps each). Durations come from source constants; real finger
travel time is [hyp].

| # | Step | Commands | Min duration | Exit check |
|---|---|---|---|---|
| 0 | Restore | `rewind.restore(evaluator, snap, do_regrasp=False)` (`dagger:…/rewind.py:152`); `policy.reset()`; fixed seed (`seed_everything`, `dagger:…/eval.py:646`) | — | `held_objects()` matches the snapshot |
| 1 | Open in place | arm/torso = current qpos; base = 0; failing gripper = **+1.0**; other gripper unchanged (keeps anything it holds) | finger travel 0.05 m at the 0.25 m/s URDF limit ≈ 0.2 s → **≥ 6 steps**; the release window (4 substeps) fits inside | both fingers ≥ 0.049 |
| 2 | Retreat (optional) | IK-step targets along −approach, or base −x | ~5–10 steps | — |
| 3 | Re-approach | **hand back to the follower** with the phase *held* at "pick up X" (minimal variant); or a scripted return to the pre-failure EEF pose ± offset (needs a target pose, so privileged or perception) | policy-dependent | fingers contact X |
| 4 | Close and dwell | gripper = −1, arm quasi-static | travel ≤ 6 + dwell 0.3 s = 9 → **≥ 15 steps**. Lifting earlier resets the window (`robot.py:874-876`). | `grasped(arm, X)` |
| 5 | Verify / budget | predicate check; at most R attempts, then advance as today | — | — |

- **Minimum.** Steps 0 + 1, then the follower re-attempts under the held phase: about **6 override steps**. This is
  essentially the 2025 correction plus the phase hold.
- **Scripted retry in place.** 1 + 4 needs about **21 override steps (0.7 s)**.
- **Stopping condition.** Neither variant needs a motion planner. The retry stops on the predicate, not on time.
