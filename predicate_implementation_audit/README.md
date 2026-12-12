# Audit of the OmniGibson implementations of `inside`, `ontop`, `nextto` and `open`

**Question.** Milestone 1 chose four BDDL predicates, which fully cover 55 of the 100 BEHAVIOR challenge
tasks. This audit asks:

- how OmniGibson actually decides each predicate;
- what a model would need to see to decide it from robot observations;
- whether ground-truth training labels can be extracted from existing data;
- whether the four-predicate vocabulary still holds.

**Method.** I read the source, joined the challenge goals to the concrete scene objects they bind to, and
analysed visual observability. I did not launch OmniGibson, use a GPU, generate rollouts, or modify any
source or earlier outputs.

**Evidence labels**, used throughout:

| Label | Meaning |
|---|---|
| **[code]** | Verified by reading the implementation. `[S#]` points to `source_references.md`. |
| **[data]** | Verified by the static audit script on real task and asset files (`evidence/`). |
| **[analysis]** | My reasoning about visual observability, derived from the verified rules but not measured. |
| **[rec]** | Research recommendation. |
| **[unverified]** | A plausible fact I could not check without running the simulator or decrypting assets. |

---

## Summary

| Predicate | What OmniGibson actually checks [code] | Main gap between simulator truth and vision [analysis] | Verdict [rec] |
|---|---|---|---|
| `inside(A,B)` | The center of A's bounding box lies inside B's **annotated cavity volume** (the convex hull of a `fillable`/`openfillable` meta-link mesh). Door/lid state is ignored. | A can be inside and **completely invisible**: closed fridge, cabinet, toolbox, car, deep bin. 87 of 465 goal atoms in the 55 tasks have a container that must also end closed. Only the single center point counts. | **Suitable, but requires temporal observations / context.** Needs memory of placement. |
| `ontop(A,B)` | A **touches** B (nonzero PhysX contact impulse), B is hit by a vertical ray **down** from A's center, and B is **not** hit by the ray **up**. | Millimetre contact (hovering vs resting) is not visible. The relation is non-transitive (A on C on B is not `ontop(A,B)`). The support must lie under A's center. | **Suitable for the initial visual classifier.** Down-weight or hard-mine frames around grasp/release. |
| `nextto(A,B)` | The gap between the two axis-aligned boxes is ≤ (sum of both boxes' 6 dimensions)/18, **and** a horizontal ray from either object's center hits the other. | Thresholds are **3.2–4.2 cm** for the tableware, can, and glass pairs (`setting_the_table`, `setup_a_bar_for_a_cocktail_party`). Boxes are world-axis aligned, so the label changes with rotation, and the world axes are not observable in egocentric views. The ray-alignment rule is not intuitive. | **Potentially problematic; reconsider.** Treat as a 3D-geometric predicate, or defer. |
| `open(A)` | **Any** relevant joint is more than **5 %** of its range away from the closed end (same fraction for revolute and prismatic). Models without annotation use all joints. | "Slightly ajar" already counts as open. Multi-door objects are open if any one part is. Otherwise the state is directly visible. | **Suitable for the initial visual classifier.** Learn the raw state, plus continuous openness. |

**Is the vocabulary still appropriate?** [rec]

- **As the checkpoint vocabulary (55 tasks): yes.** All four predicates have unambiguous, cheaply
  extractable simulator labels. Their goal objects all resolve to real models with the required volumes or
  joints [data].
- **As "four interchangeable visual classifiers": no.** I recommend staging the work:
  1. Start with `open`, `ontop`, and `inside` (visible cases). These fully cover 47 tasks per Milestone 1.
     Give the checkpoint tracker memory, so it can carry `inside` through occlusion.
  2. Add `nextto` as a depth-based geometric module rather than an end-to-end visual classifier. This
     restores the remaining 8 tasks.
- **Do not swap in `covered` now.** Milestone 1 showed it adds 4 tasks, but it is a different
  (particle-based) visual problem.

**Most consequential findings**

1. **The official replay config would corrupt `ontop` and `nextto` labels.**
   - `scripts/learning/replay_obs.py` replays with `include_contacts=False`. That sets
     `gm.VISUAL_ONLY = True` and disables every collision shape [code S62, S64].
   - `Touching` (the `ontop` gate) needs PhysX contacts. The legacy rays behind `ontop` and `nextto` are
     PhysX scene queries [S13, S16].
   - Labels must therefore come from a **contact-enabled** replay of the raw HDF5 demos. Those store the
     full simulator state at every step [S60].
2. **Three code versions are in play** [code]:
   - Repo (3.9.2) and `og/src` (used by the existing pi0.5 workflow) are byte-identical for all predicate
     code.
   - The container's built-in `/behavior-src` (3.9.3) reimplements every predicate as Warp GPU kernels.
   - The truth rules are the same, with small differences (§2.3). Label with one pinned version.
3. **Existing local rollouts cannot provide labels.** `og/out/*` holds only videos and final metrics
   [data].
4. **The evaluator exposes a clean seam for the tracker.**
   - `CompiledTask.check_goal(evaluate_fn)` evaluates the whole BDDL tree through a callback
     `(PredicateClass, *instance_names) → bool` [S1–S3, S6].
   - A tracker can reuse BDDL's own quantifier logic by passing a callback that reads classifier beliefs
     instead of simulator state.

---

## 1. Scope, evidence, and reproduction

**Read:**
- the four predicate states and their dependencies (AABB, Touching, Adjacency, contact API, caching);
- the BDDL evaluation chain;
- the data collection and playback wrappers;
- sensor modalities;
- the fillable-volume authoring guide.

All three code trees were compared; their exact paths are in `source_references.md`.

**Run** (CPU only, about 13 s): `scripts/run_audit.sh`. It does the following:
1. Compiles all 100 `problem0.bddl` goals through `bddl.activity`, after expanding wildcard instances
   (`cabinet.n.01_*`) exactly as each 2026 task template binds them.
2. Joins every grounded `inside`/`ontop`/`nextto`/`open` atom to its concrete sim objects: category, model,
   scale, and `fixed_base` from the template; `fillable`/`openfillable` meta-links from
   `object_inventory.json`; openable-joint annotations and bounding-box size from the asset `metadata.json`.
3. Writes SHA-256 hashes of every cited source file in both the repo and image trees.

It reproduces Milestone 1's count of **55 fully covered tasks**.

**Atom counts differ from Milestone 1.** Atom counts here include wildcard expansion (for example,
`hiding_Easter_eggs` quantifies over 26 trees), so they are higher than Milestone 1's. Task counts match.

**Files in this directory**

| File | Content |
|---|---|
| `README.md` | This report |
| `predicate_comparison.csv` | 32 aspects × 4 predicates, each tagged with its evidence type and refs |
| `training_data_requirements.md` | Label-extraction pipeline, sampling strategy, and checks |
| `source_references.md` | Claim IDs S1–S66 mapped to files, functions, and line ranges in both code trees |
| `scripts/audit_goal_objects.py`, `scripts/run_audit.sh` | Static audit (no simulator) |
| `evidence/goal_atoms_four_predicates.csv` | 824 grounded atoms with their bound objects, meta-links, sizes, and estimated thresholds |
| `evidence/goal_object_summary.json` | Aggregates per predicate for all 100 tasks and for the 55 covered tasks, plus provenance |
| `evidence/source_snapshot_sha256.txt` | Hashes of the cited files in both trees |

```bash
predicate_classifier/predicate_implementation_audit/scripts/run_audit.sh   # regenerates evidence/
```

---

## 2. How a grounded atom is evaluated

### 2.1 The chain [code]

```
BehaviorTask._create_termination_conditions        PredicateGoal(check_goal_fn=...)         [S6]
  └─ PredicateGoal._step  (every env step)         -> compiled_task.check_goal(evaluate_fn)   [S7, S3]
      └─ evaluate_state(goal_conditions)           one HEAD per top-level conjunct            [S2]
          └─ Conjunction / Universal / Existential / NQuantifier / ForPairs / Negation .evaluate
              └─ Predicate.evaluate                -> evaluate_fn(type(self), *inputs)        [S1]
                  └─ BehaviorTask._evaluate_predicate: instance name -> sim object via object_scope
                      └─ evaluate_bddl_predicate: PREDICATE_TO_STATE[cls]                     [S4, S5]
                          ├─ binary: objA.states[Inside|OnTop|NextTo].get_value(objB)
                          └─ unary:  obj.states[Open].get_value()
```

### 2.2 Semantics that matter for a learned replacement [code]

- **Missing objects evaluate to False.** If either object is `None` or not initialized, the atom is False
  [S5]. Under negation the literal becomes True, so `not inside` holds for a missing object.
- **Quantifiers range over declared instances.** They cover only the instances declared in `:objects`.
  Wildcards (`X_*`) are expanded per scene to "all X in the room" before compilation, and never appear in
  goals [S9]. The tracker therefore needs scene knowledge: which cabinets exist.
- **Success is the first step at which all top-level conjuncts are true.** The episode terminates then
  [S7]. There is no notion of phase order.
- **Q-score credits only literals that changed from false to true.**
  - It is the max over ground options of (literals false at reset and true at the end) / option length
    [S8].
  - A literal true at reset (for example, "fridge closed" before the robot opened it) earns no credit.
  - Mid-episode regressions are invisible to the metric unless they persist to the end.
- **`loading_the_car` is evaluated without its closing clause.** The parser drops its second goal clause,
  `(not (open car))`, so the evaluator never checks it (Milestone 1). The audit compiles through the same
  path.

### 2.3 Code versions and their differences [code]

| Aspect | repo 3.9.2 = `og/src` | image 3.9.3 (`/behavior-src`) | Effect on labels |
|---|---|---|---|
| Evaluation model | Per call, cached until the pose or joints of the involved objects change. Asleep objects are assumed unchanged [S17]. | All pairs recomputed every sim step on GPU and read from a pinned CPU mirror, with a lazy refresh [S18] | None expected |
| `inside` hull test | Delaunay `find_simplex ≥ 0` (boundary inclusive) | Halfspace `dot < 0` (boundary exclusive) [S22] | Only on the boundary itself |
| `inside`, primitive-typed volume meshes | Supported | **Skipped** [S23] | Such containers would always be False in 3.9.3. Whether any goal container uses them is **[unverified]** (needs USD). |
| `ontop`, vertical ray origin | A's bottom surface, found by a pre-shot ray [S15] | A's AABB center | Differs only if part of B lies inside A's AABB, between its center and its bottom |
| `Touching` | AND of two directional queries; explicitly False if both objects are kinematic-only [S13] | Contact matrix, symmetrized by OR; no explicit kinematic rule | PhysX does not normally generate kinematic–kinematic contacts **[unverified]**. The audit found 0 goal pairs with both objects kinematic [data]. |
| Cloth | AABB from particles | Cloth excluded from AABB and Adjacency | No goal object in the 100 tasks is cloth [data] |
| Horizontal rays | 20 rays (16 unique directions) | 16 rays | None |

The challenge recommends `v3.9.2` for replay (`docs/challenge/updates.md`). **[rec]** Label with 3.9.2 (repo
or `og/src`) and spot-check against 3.9.3.

### 2.4 Shared building blocks [code]

- **AABB** [S12]
  - The world-axis-aligned box of the object's **collision-mesh** vertices, over all links.
  - It changes when doors open and when the object rotates.
- **Touching** [S13]
  - True iff PhysX reports a **nonzero contact impulse** between any link of A and any link of B at the
    most recent physics step in which either body was awake.
  - Sleeping pairs keep their last value. There is no force threshold and no proximity tolerance.
- **Adjacency rays** [S15]
  - Directions: ±Z plus 16 horizontal directions 22.5° apart, each up to 5 m long.
  - A ray counts as hitting B if it hits **any** of B's collision geometry anywhere along its length. Hits
    are not limited to the first hit, so **intermediate objects do not block it**.
- **`kinematic_only`** [S14]
  - True if the object has a fixed base, no articulated joints, and no attachment. This covers floors and
    most fixed furniture.
- **Default states** [S11]
  - `Inside`, `OnTop`, and `NextTo` exist on every object.
  - `Open` exists only for `openable` objects with at least one non-fixed joint [S54].

---

## 3. `inside(A, B)`

### 3.1 Implementation [code]

| Item | Finding |
|---|---|
| File and function | `object_states/inside.py`.<br>• 3.9.3: `_inside_aabb_prefilter_kernel`, then `_inside_halfspace_test_kernel` / `_inside_mesh_reduce_kernel`.<br>• 3.9.2: `Inside._get_value`, lines 240–263.<br>[S21, S22] |
| Classes | `Inside` (→ `AABB`, `KinematicsMixin`); container volumes from `contains.CONTAINER_META_LINK_TYPES = ["fillable", "openfillable"]` [S20] |
| Rule | Let `p` = the center of A's AABB. True iff (1) `p` is inside B's whole-object AABB, **and** (2) `p` is inside the convex hull of at least one visual mesh of a `fillable` or `openfillable` meta-link of B. |
| Thresholds | None in the getter. The 5 cm / 10° / 1 cm / 1° constants apply **only to the sampler** [S25]. |
| Simulator information | Collision-mesh AABBs; the current pose of the link that carries the volume mesh. **No** ray casts, contacts, or joint states. |
| Metadata | B must own a fillable or openfillable meta-link (authored per model). Otherwise the atom is always False. BDDL authoring requires B's synset to be `fillable` [S10]. |
| Unavailable state | Object missing → False [S5]. B is cloth → `ValueError` [S24]. 3.9.3: no AABB index → False; object not in the state index → `KeyError` [S18]. |

### 3.2 Answers to the specific questions [code + data]

**Does it require complete containment?**
- **No.** Only one point is tested: A's AABB center.
- A long object sticking out of a basket is inside if its center is in the volume.
- An object perched on top of other contents, with its center above the volume top, is not.
- The code still carries a TODO to "consider using the collision boundary points" [S22].

**How does it handle open vs closed containers?**
- **It does not check them.** The getter never reads joints [S24].
- For hinged-door cabinets and fridges the volume is attached to the base link. For drawers, each drawer
  link has its own volume that moves with it [S26].
- So an object in a closed fridge is inside, and an object in a pulled-out drawer is still inside.
- Opening doors enlarges B's AABB, but the prefilter is only a coarse gate.

**Can an object be inside while completely invisible?**
- **Yes, routinely.** In the 55 covered tasks [data]:
  - 158 of 465 `inside` goal atoms (34 %) are in articulated containers (fridges, cabinets, toolbox, car,
    recycling bins, hinged jar);
  - 87 atoms (19 %), in 12 tasks, have a container that must **also end closed**:
    `boxing_food_after_dinner`, `bringing_paper_to_recycling`, `can_meat`, `carrying_in_groceries`,
    `cleaning_up_plates_and_food`, `clearing_food_from_table_into_fridge`, `freeze_fruit`,
    `outfit_a_basic_toolbox`, `put_together_a_basic_pruning_kit`, `putting_away_Halloween_decorations`,
    `putting_dishes_away_after_cleaning`, `rearranging_kitchen_furniture`.
- For those 87 atoms the goal state is, by construction, invisible to the robot.

**Does it depend on container geometry or annotated dimensions?**
- **It depends on the annotated volume, not the visible walls.**
  - The volume is authored per model, by ray-cast fitting from a seed point or by hand from convex
    primitives.
  - It "should end near the top of the cavity, but it can be slightly above or slightly below" [S26].
- `openfillable` volumes (open-sided furniture such as bookcases) "may be overapproximations" [S26].
- Among the goal containers [data]: 39 models have `fillable` volumes, and 5 have `openfillable`
  (`bookcase` ×3 and `trash_can` ×2, 45 of the atoms). All 44 goal-container models have a volume, so no
  goal atom is trivially always-False.
- **[unverified]** The hull is taken per USD visual mesh [S22]. If a multi-cavity volume were exported as a
  single mesh, its convex hull would span the gaps between cavities, such as shelf boards. The authoring
  guide asks for disjoint pieces, but the USD topology could not be inspected (assets are encrypted).

### 3.3 Visual observability [analysis]

| Question | Assessment |
|---|---|
| What decides it | A's 3D center relative to the cavity. The cavity is an annotation that vision must infer from rims, walls, and interior. |
| RGB | Works for open-topped containers seen from above when the contents are visible (baskets, bowls, ice bucket, tote). Weak for deep containers seen obliquely (bucket, trash can, toy box, recycling bin). Impossible for closed containers. |
| Depth | High value. "In" vs "behind" vs "on the lid" is a 3D question, and the center of a partly visible object needs amodal 3D reasoning. |
| Both objects visible? | The container must be visible. A, if visible, decides positives directly; if A is hidden, the frame is undecidable on its own. |
| Crops vs context | A crop of A alone is insufficient. The minimum is the container, including its opening and interior, plus A's region. Scene context identifies *which* container. |
| Occlusion | This is the dominant failure mode: closed doors and lids, container walls, the gripper during placement. |
| Single frame? | Only when A is visible inside an open container. |
| Multiple frames? | **Yes** for closed or deep containers. The decision then rests on remembered events: A entered, the door closed, A was not seen leaving. |

**Simulator-specific pitfalls**
- The center-point rule.
- The volume top may not coincide with the rim.
- `inside` and `ontop` are not mutually exclusive. An object resting on the floor of an open-topped
  container can also satisfy `ontop(A, container)`, unless a handle or another part of the container lies
  above A's center.

**Verdict [rec]: suitable, but requires temporal observations or additional context.** Train the frame
classifier on frames where the evidence is visible. Let the tracker handle persistence (§8).

---

## 4. `ontop(A, B)`

### 4.1 Implementation [code]

| Item | Finding |
|---|---|
| File and function | `object_states/on_top.py`.<br>• 3.9.3: `_on_top_kernel`, lines 26–54.<br>• 3.9.2: `OnTop._get_value`, lines 43–52.<br>[S30] |
| Classes | `OnTop` → `Touching` [S13], `Adjacency`/`VerticalAdjacency` [S15], `AABB` |
| Rule | `Touching(A,B)` ∧ B hit by A's −Z ray ∧ ¬(B hit by A's +Z ray) |
| Thresholds | Contact impulse ≠ 0; vertical rays are 5 m long. There is no height-gap tolerance. |
| Simulator information | **PhysX contacts** plus **ray casts** against collision meshes. |
| Metadata | None beyond collision geometry. BDDL requires B to be rigid or soft [S10]. |
| Unavailable state | Missing object → False. Missing upstream index → False. B is cloth → `ValueError`. In 3.9.2, both objects kinematic-only → Touching False [S13, S31]. |

### 4.2 Answers to the specific questions [code + data]

**Contact requirements.**
- A nonzero contact impulse between *any* links of A and B [S13].
- Being near is not enough, and the contact does not need to be the support contact.
- Contacts persist while both bodies sleep [S13].

**Relative vertical position.**
- The only test is ray topology: B must be under A's AABB center, at any distance up to 5 m.
- B must also not be above that center.
- Consequence: A on a shelf of a single-object bookcase or cabinet, with B above A as well, is **not**
  `ontop`. In the 55 tasks no `ontop` goal has a bookcase or shelf as its support (bookcases appear only in
  `inside` goals) [data].

**Partial overlap.**
- It qualifies iff the vertical line through A's AABB center hits B.
- An object resting on an edge, with its center past the edge, is False even though it touches.

**Resting vs hovering.**
- Distinguished only by contact. A hovering object (held by the robot, or mid-fall) is False at any height.
- A held object pressed onto B is True; grasping is not considered.
- Stacking is non-transitive: A on C on B gives `ontop(A,C)` and not `ontop(A,B)`, because A does not touch
  B.

**Goal facts** (55 tasks, 86 atoms, all positive) [data]:
- About 40 % of the supports (34 of 86) are fixed or kinematic: floors 13, bed, desk, countertop,
  nightstand, sinks, lawn.
- Many are small movable objects: stacks of comic books, hardbacks, notebooks, plates.
- There are no kinematic–kinematic pairs.

### 4.3 Visual observability [analysis]

| Question | Assessment |
|---|---|
| What decides it | Contact plus support geometry |
| RGB | The support relation is usually visible. The contact interface is a few millimetres and is self-occluded by A's own base, but rendered shadows and the absence of a gap are strong cues. |
| Depth | Helpful for vertical alignment. It cannot resolve millimetre gaps. |
| Both objects? | Yes, plus the interface region. For huge supports (floor, bed), an A-centred crop with local surface context suffices. |
| Crops vs context | A crop around the union of the two boxes is usually enough, and context matters little. |
| Occlusion | Moderate: the hand during placement, or a top-down view of a stack. |
| Single frame? | Yes for settled states. Ambiguous for the few frames around grasp and release, where an object hovers within a centimetre. |
| Multiple frames? | Helpful at transitions: the object stops moving and the gripper opens. |

**Verdict [rec]: suitable for the initial visual classifier.** Treat the ±k frames around touching flips as
a transition bucket: evaluate on it, but down-weight it in training. **Labels require contact-enabled
replay** (§0 of `training_data_requirements.md`).

---

## 5. `nextto(A, B)`

### 5.1 Implementation [code]

| Item | Finding |
|---|---|
| File and function | `object_states/next_to.py`.<br>• 3.9.3: `_next_to_kernel`, lines 21–86.<br>• 3.9.2: `NextTo._get_value`, lines 16–58.<br>[S40–S42] |
| Classes | `NextTo` → `AABB`, `Adjacency`/`HorizontalAdjacency` |
| Rule | `gap ≤ threshold` ∧ (some horizontal ray from A's center hits B ∨ some horizontal ray from B's center hits A). The rule is symmetric. |
| Distance | `gap` = Euclidean norm of the per-axis separations between the two **world-axis-aligned AABBs**. This is box-to-box distance, and it includes vertical separation. |
| Threshold | `mean_xyz(dims_A + dims_B) / 6` = `(Σdims_A + Σdims_B) / 18`. It is relative to the objects' sizes. |
| Rays | 16 horizontal directions 22.5° apart, at the shooting object's center height, 5 m long. Hits pass through intermediate objects. |
| Simulator information | AABBs and ray casts against collision meshes; no contacts. In 3.9.2 the rays are PhysX scene queries, so collision shapes must be enabled [S16]. |
| Metadata | None. BDDL requires both objects to be non-substances [S10]. |
| Unavailable state | Missing object → False. Missing AABB/Adjacency index → False [S43]. |

### 5.2 Answers to the specific questions [code + data]

**How distance and adjacency are defined.**
- Two independent tests are required:
  - a metric test on box-to-box distance, scaled by object size;
  - a topological test: is B in A's horizontal "line of sight", ignoring occluders?
- Stacked objects (gap 0) usually fail the ray test.
- Objects far apart but with an occluder between them can pass the ray test and fail on distance.

**Centers, boxes, or surfaces?**
- Boxes for distance.
- Centers as ray origins.
- Collision surfaces as ray targets.

**Orientation and horizontal requirements.**
- There is no requirement on the objects' orientation.
- Because the boxes are **world-axis aligned**, rotating an object changes its box, and so changes both the
  gap and the threshold, even if the object does not move.
- Rays are horizontal at center height, so vertically offset pairs can fail even when they are close.

**Sensitivity** [data], using estimated thresholds from the canonical box × scale:
- **3.2–4.2 cm** for tableware, cans, glasses, and sandals: 22 of the 45 non-tree goal atoms. Examples:
  `setting_the_table` fork/knife–plate 3.4–3.5 cm; `setup_a_bar_for_a_cocktail_party` can–can 3.2 cm and
  glass–bottle 4.1 cm.
- 7.4–9.4 cm for coffee-station items.
- 10 cm for floor tiles.
- 20–96 cm when furniture or trees are involved.

For small pairs, a 1–2 cm nudge or a rotation flips the label. 78 of the 123 goal atoms come from one task:
`hiding_Easter_eggs`, which has an `exists` over 26 trees.

### 5.3 Visual observability [analysis]

| Question | Assessment |
|---|---|
| What decides it | Metric 3D extents of both objects, their gap, and their horizontal alignment |
| RGB | Gives relative layout but not metric scale. **Estimate:** a 3.4 cm gap at 1.5 m spans about 8–14 px of a 720-px image, assuming a 60–90° horizontal FOV (camera intrinsics not inspected). So the boundary sits at a few pixels. |
| Depth | **Essential.** The released `depth_linear` is log-quantized, and its error at these scales was not measured. |
| World-frame dependence | The boxes are aligned to the *world* axes. Challenge observations exclude the robot's global pose (`docs/challenge/evaluation.md`), so the world yaw relative to the camera is not observable. The exact box gap is therefore not recoverable from observations even with perfect depth. The error is largest for elongated, rotated objects such as cutlery. |
| Both objects? | Yes, plus the space between them. |
| Crops vs context | A crop of the union region plus depth; context helps with scale. |
| Occlusion | If either object is hidden, the frame is undecidable. The simulator ignores intervening objects, but vision cannot. |
| Single frame? | Possible with good depth when the pair is far from the threshold. Near the threshold the label is noisy for any model. |
| Multiple frames? | Useful for smoothing jitter at the threshold. |

**Verdict [rec]: potentially problematic; reconsider as a learned visual predicate.** Two options:
- **(a)** Compute it from estimated 3D boxes (depth + instance masks) with an explicit margin and
  uncertainty, instead of learning it end to end.
- **(b)** Defer it to phase 2. That costs 8 fully covered tasks (55 → 47; Milestone 1).

If it is learned anyway, predict `gap/threshold` and the ray-alignment flag as auxiliary targets
(`training_data_requirements.md` §3.3).

---

## 6. `open(A)`

### 6.1 Implementation [code]

| Item | Finding |
|---|---|
| File and function | `object_states/open_state.py`.<br>• 3.9.3: `_open_update_kernel`, lines 20–50.<br>• 3.9.2: `Open._get_value`, lines 172–201, with `_is_in_range`.<br>[S53] |
| Classes | `Open`, an absolute state that reads only joint positions |
| Rule | For each relevant joint *j* with direction *d*: `closed_end` = lower limit if *d* = +1, else upper. `thr = 0.95·closed_end + 0.05·open_end`. The joint is open if it is strictly past `thr` toward `open_end`. The **object** is open iff **any** relevant joint is open. "Both-sides" objects must be open from both sides [S51, S53]. |
| Thresholds | `JOINT_THRESHOLD_BY_TYPE = {revolute: 0.05, prismatic: 0.05}`, identical for all categories [S50] |
| Simulator information | Articulated joint positions and limits only |
| Metadata | `openable` ability. The USD metadata may set `openable_joint_ids` (with optional per-joint direction) and `openable_both_sides`. **If absent, all joints are relevant, with the closed end at the lower limit** [S52]. |
| Unavailable state | Missing object → False, so `not open` → True [S5]. No joints → no `Open` state [S54], so a query raises `KeyError`. |

### 6.2 Answers to the specific questions [code + data]

**How joint positions decide open vs closed.**
- The rule above, with an OR across joints.
- For one cabinet with two doors, a single door just past its threshold means the cabinet is open.

**Different thresholds per category?**
- **No per-category constants.** The effective threshold varies per model because it is 5 % of each joint's
  own range, and because metadata selects which joints count and which direction is "open".
- Illustrative values (joint ranges were not inspected):
  - a 0–90° door crosses at 4.5°, about a 4.7 cm gap at the edge of a 60 cm door;
  - a drawer with 0.4 m of travel crosses at 2 cm.

**Goal facts** [data]:
- 24 `open` atoms in the 55 tasks, **all negated**.
- 13 distinct models; only **3** carry `openable_joint_ids` in `misc/metadata.json` (two fridges and a
  hinged jar).
- The other 10 (top and bottom cabinets, car, laptop, toolbox, recycling bin) would use the all-joints
  default. **[unverified]** At runtime OmniGibson reads metadata from the USD custom data, not this JSON
  [S19]. The car (8 links) is the case to check: any non-door joint would count.
- No goal model is "both-sides".

**Inferable from RGB or depth?** [analysis]
- Mostly yes from a frontal or oblique view of the articulated part.
- Depth helps to separate the door plane from the frame, and to see drawer protrusion.
- Side views and arm occlusion during manipulation are the hard cases.
- With multiple parts, every part must be visible to certify "closed".

**Partially open objects.**
- **Yes, they are ambiguous.** The 2–10 % openness band is visually subtle, and the simulator calls 5 %
  open.
- **[rec]** Store the continuous fraction `(q − closed)/(open − closed)` and train it as an auxiliary
  target.

### 6.3 Visual observability [analysis]

| Question | Assessment |
|---|---|
| Visible in RGB | Yes for most doors, lids, and drawers seen from the front. Subtle near the threshold. |
| Depth | Moderate to high value |
| Both objects? | Not applicable (unary). The crop must cover the **whole** articulated object, not only the handle being manipulated. |
| Occlusion | The robot arm during open/close; large objects partly out of the head camera's view |
| Single frame? | Yes when all relevant parts are visible |
| Multiple frames? | Only to bridge occlusion during manipulation |

**Raw state vs goal.** Goals only require "closed", but positives exist mid-episode: every *open door/drawer/lid* skill segment. The classifier
can learn the raw state as requested [data + rec].

**Verdict [rec]: suitable for the initial visual classifier.**

---

## 7. Observability at a glance [analysis]

| | `inside` | `ontop` | `nextto` | `open` |
|---|---|---|---|---|
| Decision variable | Center in cavity | Contact + support under center | Size-relative box gap + horizontal alignment | Joint fraction past 5 % |
| RGB alone | Open containers only | Mostly | Weak (scale) | Mostly |
| Depth gain | High | Medium | Essential | Medium |
| Both objects needed | Container yes; A if visible | Yes | Yes | Not applicable |
| Crop sufficient | No (container interior + context) | Pair union | Pair union + depth | Whole-object crop |
| Hidden-but-true cases | **Frequent** (closed / deep containers) | Rare | Rare | Rare |
| Single frame | Sometimes | Usually | Usually (with depth) | Usually |
| Temporal need | **High** (persistence) | Transitions | Smoothing | Low |
| Simulator-rule artefacts | Center point; volume top; openfillable over-approximation | Non-transitive; center-over-support; shelf veto | World-axis boxes; occluders ignored | Any-joint OR; all-joints default |

---

## 8. Predicate classifier vs checkpoint tracker

### 8.1 What each component needs [rec]

**A. Predicate classifier** (perception)

- **Inputs:**
  - RGB-D from the head camera and/or wrist cameras, or a short clip;
  - an identity query for each argument, such as an instance mask or box for A and B;
  - optionally, robot-relative camera poses (in the LeRobot data) and intrinsics (from the sensor config).
- **Outputs:**
  - `P(pred | obs, identities)`;
  - **an observability or confidence output**, meaning "this frame lets me decide";
  - auxiliary geometric targets: openness fraction, `gap/threshold`, touching.
- **Problems it owns:**
  - grounding the query to pixels;
  - amodal 3D reasoning (the center of a partly visible object);
  - contact and support inference;
  - articulation estimation;
  - visibility estimation;
  - calibration.
- **Identity grounding is its own problem.** In training, use ground-truth masks from replay
  (`seg_instance_id`). Challenge evaluation forbids ground-truth segmentation and object state
  (`docs/challenge/evaluation.md`), so a deployed system needs its own detector and tracker. Report
  classifier results separately with oracle grounding and with predicted grounding.

**B. Checkpoint tracker** (symbolic)

- **Inputs:**
  - the compiled BDDL goal, with wildcards expanded for the scene [S3, S9];
  - the mapping from BDDL instances to tracked object IDs;
  - per-frame classifier outputs with confidences and observability;
  - optional action context (gripper state, current skill).
- **State:** a belief per grounded atom: true / false / unknown, last-observed time, and evidence source.
- **Evaluation:**
  - the satisfaction of each top-level conjunct and of each ground option, through BDDL's own tree;
  - pass `evaluate_fn = lambda cls, *insts: belief[(cls, insts)]` to `compiled_task.check_goal` and
    `ground_goal_state_options` [S1–S3].
- **Problems it owns:**
  - quantifiers (`forall`, `exists`/binding choice, exactly-N `forn`, `forpairs` matching);
  - persistence under occlusion: `inside(A, fridge)` stays true while the door is closed unless A was seen
    leaving;
  - hysteresis near thresholds;
  - **regression detection**: a satisfied atom later becomes false (door reopened, object removed);
  - progress accounting consistent with the Q-score (credit only false → true changes) [S8];
  - deciding when to re-query the classifier (event-driven, after manipulation of the involved objects).

### 8.2 Perception vs symbolic split [rec]

| Problem | Owner |
|---|---|
| Which pixels are "the" fridge or plate | Perception (grounding) |
| Is A in, on, or next to B, or is B open, in this frame | Perception |
| Is the evidence visible in this frame | Perception (observability head) |
| Is A still inside after the door closed | Tracker (persistence) |
| Which cabinet satisfies `exists ?c (inside ?x ?c)` | Tracker (binding), using perception queries |
| Flicker at `nextto` / `open` thresholds | Shared: perception margins plus tracker hysteresis |
| An atom satisfied earlier is now false | Tracker (regression), triggered by perception |
| Whether all goals hold now | Tracker, via BDDL's `check_goal` |

---

## 9. Recommendations [rec]

1. **`inside`: suitable, but requires temporal observations / context.**
   - Learn it on visible-evidence frames.
   - Pair it with tracker persistence for the 19 % of goal atoms whose containers must end closed.
   - Report results separately for open-topped, articulated, and openfillable containers.
2. **`ontop`: suitable for the initial visual classifier.**
   - Labels need contact-enabled replay.
   - Down-weight frames at touching transitions, and mine hover and stack hard negatives.
3. **`nextto`: potentially problematic; reconsider.**
   - Its decision boundary is a few centimetres for most goal pairs, depends on world-axis boxes that
     egocentric observations cannot recover, and adds a non-intuitive ray-alignment condition.
   - Treat it as a 3D-geometric predicate on estimated boxes, or defer it to phase 2 (−8 tasks).
4. **`open`: suitable for the initial visual classifier.**
   - Learn the raw state, with continuous openness as an auxiliary target.
   - Audit the 10 models without annotations at runtime.
5. **Vocabulary.**
   - Keep the four-predicate set as the checkpoint vocabulary.
   - Build classifiers in the order open → ontop → inside (47 tasks fully covered).
   - Then add nextto as a geometric module (55 tasks).
   - Do not swap in `covered`.
6. **Labelling.**
   - Use the raw HDF5 replay with `include_contacts=True` and the 3.9.2 code.
   - Validate on final-frame goal consistency before training (`training_data_requirements.md` §5).

---

## 10. Verified implementation details vs research recommendations

**Verified by reading code** [code]:
- every truth rule, threshold, and dependency in §§2–6;
- the evaluation chain and missing-object behaviour;
- the version differences;
- that `include_contacts=False` sets `VISUAL_ONLY`, which disables collisions;
- that legacy rays are PhysX scene queries;
- that HDF5 collection stores the full state every step;
- that playback supports custom sensors and a per-step callback;
- that the segmentation and occlusion-ratio modalities exist.

**Verified by static data audit** [data]:
- 55 fully covered tasks;
- the per-predicate atom counts;
- that every goal object in the 55 tasks resolves to a template object;
- container volume types (39 fillable, 5 openfillable, 0 missing);
- articulated and must-end-closed `inside` atoms;
- the kinematic support share;
- the estimated `nextto` thresholds;
- `openable_joint_ids` coverage in `misc/metadata.json`;
- no cloth goal objects;
- that existing local rollouts contain no per-step state.

**Not verified** [unverified]:
- that runtime USD metadata matches `misc/metadata.json`;
- joint ranges and directions;
- whether any goal container uses primitive-typed or single-mesh multi-cavity volumes;
- the actual label fidelity under contact-enabled replay;
- that `inside`/`open` are unaffected under visual-only replay;
- LeRobot frame ↔ HDF5 step alignment;
- that PhysX does not report kinematic–kinematic contacts;
- the head-camera intrinsics used for the pixel estimate.

**Analysis and recommendations** [analysis, rec]:
- all visual-observability assessments (§§3.3, 4.3, 5.3, 6.3, 7);
- the classifier/tracker design (§8);
- the verdicts and vocabulary staging (§9);
- the whole sampling strategy in `training_data_requirements.md`.

---

## 11. Limitations

- **Static audit inputs.**
  - The audit uses each task's instance-0 template. Other instances may bind different objects, which was
    not checked.
  - Assets are `VERSION 3.9.0`, while the code is 3.9.2 / 3.9.3.
  - Sizes come from canonical `bbox_size × scale`, which only approximates the world-frame AABB.
  - The kinematic flag is a proxy (`fixed_base` and no `joint` meta-link tag).
- **No simulator execution.** Label noise from replay (1 ms physics step after each `load_state`, sleeping
  contacts) is untested.
- **Observability is reasoned, not measured.** The first experiment should quantify it on replayed frames,
  as in `training_data_requirements.md` §5.
