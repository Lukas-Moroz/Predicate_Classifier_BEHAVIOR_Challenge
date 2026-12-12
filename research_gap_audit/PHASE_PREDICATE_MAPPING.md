# Phase-to-predicate mapping: 9 new-50 tasks, 152 planner phases

Stage 0, Workstream 2. 2026-11-30. CPU-only and static; no replay was run.

The table is `PHASE_PREDICATE_MAPPING.csv`, one row per phase the planner issues. To regenerate:

```bash
cd predicate_classifier/research_gap_audit/stage0/scripts
python3 phase_predicate_mapping.py --force    # automatic columns -> ../evidence/phase_mapping_auto.csv, task stats
python3 phase_predicate_annotate.py --force   # rules + per-phase overrides (each with a reason) -> ../../PHASE_PREDICATE_MAPPING.csv
python3 ordering_variants.py --force          # how demos deviate from the plan -> ../evidence/ordering_variants.json
```

Input hashes are in `stage0/evidence/phase_mapping_inputs.sha256`.

**What this table is not.**
- `support_*` columns measure **annotation agreement across the 200 demos**, not physics.
- `transition_verified` is "no" on every row. Whether each postcondition actually flips between phase start and end in the demos needs contact-enabled replay (§5).

## 1. Inputs and task selection

**Planner sequence.**
- The submission `PhasePlanner` serves one fixed plan per new-50 task (IDs 50-99): `new50_phase_plans.json`, read with `git show f15b93a9e:challenge_experiments/phase_done/new50_phase_plans.json`.
- Each plan is the annotated sequence of **one** held-out source demo. For all 50 tasks, the plan length equals that demo's annotated segment count, so plan phase *i* = source segment *i*.
- **Tasks 0-49 have no planner.** They are served by pt50 with task-only prompts. The vocabulary requirement "use the phase sequence issued by the existing planner" therefore restricts this mapping to IDs 50-99.

**Other inputs.**
- **Annotations.** `grasp_marker_inventory/.../skill_segments.jsonl`, pinned HF demos revision `4f50b447`: 200 demos per task.
- **BDDL goals.** `bddl_predicate_coverage/results/task_details.json`.
- **Scope grounding.** Each task's `*_0_0_template.json` `inst_to_name` plus its scene object categories. `bddl3/.../category_mapping.csv` supplies category → synset links, e.g. `nightstand` → `stand.n.04`.

**Selection.** From the 50 planner tasks I took those whose plans contain articulation, pick, place-inside and place-on phases with BDDL goals in {`inside`, `ontop`, `open`}. Each was chosen to expose a different difficulty:

| Task (ID) | Why selected |
|---|---|
| put_together_a_basic_pruning_kit (75) | Lid open→2×(pick, place in)→lid close; goal requires the lid **closed**; all single instances |
| boxing_food_after_dinner (67) | Cabinet and fridge doors; place on/in; pour; goal `not open(fridge)`; annotation/BDDL predicate conflict |
| store_honey (83) | Drawer open/close; intermediate place-on staging; obstacle (chair) phases |
| store_batteries (82) | Drawer open/close; bimanual double pick; cabinet instance ambiguity; obstacle phases |
| collecting_aluminum_cans (87) | Pick/place-inside only, bimanual, 6 identical cans; the team's most-studied task |
| cleaning_up_branches_and_twigs (68) | Lid open/close; bimanual; **variable ordering** |
| putting_dirty_dishes_in_sink (85) | Access articulations outside the BDDL scope; stacking placements |
| rearrange_your_room (88) | Place-on only; `forpairs` goal; push phase |
| carrying_out_garden_furniture (74) | Door (access only); `place on next to` (nextto exploratory); variable push phases |

## 2. Mapping rules

Each rule below is applied by `rules()` in `phase_predicate_annotate.py`. Overrides are listed in `OVERRIDES` with reasons and flagged `override=yes` in the CSV.

| Annotated skill | Postcondition (desired at phase end) | Change from start to end | Role |
|---|---|---|---|
| move to | none | – | Existing advancement. `nextto` not forced. |
| pick up from [X, S] | `grasped(robot, x)` for some x of category X **not held at phase start**, held ≥ 0.5 s | F→T | Oracle-only (`grasped`) |
| place in [X, D] | `inside(x, D) AND NOT grasped(x)`, x = the X held at phase start | inside F→T, grasped T→F | Learned + oracle |
| place on [X, D] | `ontop(x, D) AND NOT grasped(x)` | ontop F→T, grasped T→F | Learned + oracle |
| place on next to [X, D, R] | `ontop(x, D) AND NOT grasped(x)`; `nextto(x, R)` exploratory only | as above | Learned + oracle |
| open door / drawer / lid [O] | `open(O)` | F→T | Learned + oracle |
| close door / drawer / lid [O] | `NOT open(O)` | T→F | Learned + oracle |
| push to, turn to, pour, hand over, chop, … | none in the vocabulary | – | Existing advancement |

**Why the composite terms.**
- `inside` is AABB-centre-in-cavity, so it is True while the object is still held over the container.
- `pick up` must mean a *new* object, because many tasks are bimanual double picks: two consecutive "pick up the battery".
- These are the same identity rules the team's `PhaseChecker` (`baseline_held`) and reviewed placement contracts (`held = False`, `must_observe held`) already use. See `ORACLE_SWITCH_AUDIT.md` §2.3 and §2.5.

**Goal relevance** comes from string-matching each predicate's grounded synsets against the BDDL goal conjuncts. It is polarity-aware for `open`, and the `exists` cases were checked by hand. Each phase is labelled one of:
- `goal`: the postcondition is a goal atom;
- `enabling`: a grasp of a goal object;
- `access`: opening something the goal does not mention, or whose goal value is *closed*;
- `tidy`: closing something the goal does not mention;
- `staging`: a goal object put on an intermediate support;
- `incidental`: the object is outside the BDDL scope.

## 3. Findings

### 3.1 Per task

| Task | Phases | Nav | Primary | Secondary | Excluded non-nav | Demos identical to plan (all / non-nav, of 200) | Distinct sequences |
|---|---|---|---|---|---|---|---|
| put_together_a_basic_pruning_kit | 12 | 6 | 6 | 0 | 0 | 106 / **200** | 2 |
| boxing_food_after_dinner | 21 | 7 | 11 | 1 | 2 | 15 / **195** | 24 |
| store_honey | 18 | 8 | 5 | 1 | 4 | 178 / **199** | 12 |
| store_batteries | 20 | 8 | 8 | 0 | 4 | 71 / **192** | 9 |
| collecting_aluminum_cans | 20 | 8 | 12 | 0 | 0 | 147 / **198** | 13 |
| putting_dirty_dishes_in_sink | 20 | 8 | 6 | 0 | 6 | 197 / 197 | 3 |
| rearrange_your_room | 14 | 7 | 4 | 2 | 1 | 199 / 200 | 2 |
| cleaning_up_branches_and_twigs | 17 | 7 | 10 | 0 | 0 | 52 / **62** | 42 |
| carrying_out_garden_furniture | 10 | 5 | 3 | 1 | 1 | 79 / **80** | 44 |
| **Total** | **152** | **64** | **65** | **5** | **18** | | |

Primary postconditions: `grasped` 30, `inside` 19, `open`/`not open` 12, `ontop` 4.

### 3.2 Patterns

1. **Ordering disagreement is mostly navigation.**
   - Whole-sequence agreement is low for some tasks: boxing_food 15/200, store_batteries 71/200.
   - Dropping `move to` phases raises it to **192-200/200 for 7 of 9 tasks**. Demos differ mainly in how many approach moves they make.
   - Two tasks genuinely reorder (`ordering_variants.json`):
     - **cleaning_up_branches** (62/200): the lid is opened at different points (87 demos), and branches are carried one or two at a time.
     - **carrying_out_garden_furniture** (80/200): extra `push to` / `turn to` phases in 51, 43 and 17 demos.
   - Restrict Stage 1 chains to the other seven tasks, or to consistent sub-chains.
2. **Object arguments are categories, not instances, on every planner task.**
   - The inventory finds **0 exact instance names** in new-50 annotations. Of 258k arguments, 41% have a unique prefix match, 44% are ambiguous and 15% are unresolved. The original 50 tasks are 97.7% exact.
   - Examples:
     - `battery`: 3 in scope;
     - `can_of_soda`: 6;
     - `bottom_cabinet`: 6 in the scene, 2 in scope;
     - `cabinet` in store_honey: 11 in the scene, 1 in scope;
     - `chair`: 6 in the scene, 0 in scope.
   - An oracle needs a binding rule. Two rules cover nearly every primary phase: "the newly grasped instance of the category" (pick) and "the instance held at phase start" (place). Both are already used by the team's checker and detectors.
   - Containers and supports need "the in-scope instance". This is unique in 6/9 tasks. The exceptions:
     - store_batteries: 2 cabinets under an `exists` goal;
     - rearrange_your_room: 2 beds under `forpairs`, and nightstands outside the scope;
     - carrying_out: 2 floors, of which the goal names one.
   - Learned perception faces the same ambiguity without privileged identity. That belongs to the Stage 2 grounding question.
3. **Many articulation phases are not goal atoms.**
   - Only toolbox and fridge closing are goal atoms (`not open`).
   - Opening is always `access`, and in those two tasks the goal value is the opposite (closed).
   - Drawer, bin-lid and cabinet closings are `tidy`.
   - The physical postcondition is still clean. Do not score these phases against BDDL goal success.
4. **The BDDL predicate overrides the annotation verb.**
   - boxing_food: "place the plate **in** the sink", but the goal is `ontop(plate, sink)`. The team's reviewed detector confirms these phases with `OnTop`.
   - putting_dirty_dishes: "place the bowl **on** the bowl" (stacking), but the goal requires `inside(bowl, sink)` for every bowl. Whether a stacked dish's centre lies inside the sink cavity is unverified, so these phases are excluded.
5. **Incidental phases exist and are excluded.**
   - store_* move a chair: 4 phases each, object outside the BDDL scope. `ontop(chair, floors)` is satisfied by any drop.
   - putting_dirty_dishes and carrying_out open a kitchen door, a flip-up countertop and a slide door. All are outside the scope; one is unresolved as a category.
   - store_honey parks the jar on a breakfast table (secondary: a clean `ontop` for the annotated object, but not a goal atom).
6. **`open` is weak as a readiness check.**
   - BDDL `Open` fires at 5% of joint range for ANY joint (implementation audit S50/S53).
   - A door that is barely ajar satisfies "open the fridge door" but may not admit the tupperware. The team's review (astra README, HR-02) makes the same point.
   - This creates an asymmetry: the gate will rarely hold an open phase, but a premature "open" can still precede a failed placement.
7. **Visibility.**
   - `inside` in lidded or doored containers becomes unobservable after the closing phase: toolbox, fridge, drawers, recycling bin. This is the anchor's §2C memory case.
   - During the placement phase itself the container is open, and the destination is usually in the head view.
   - The ice bucket and sink are open-top, but deep walls can hide contents from low views.
   - `grasped` (oracle-only) needs no visibility.

## 4. Suitable for the initial experiment

Recommended Stage 1 chains: consistent order, unique in-scope objects, all postconditions in {`open`, `inside`, `ontop`, `grasped`}:

| Chain (plan indices) | Postconditions in order | Non-nav order agreement | Notes |
|---|---|---|---|
| **boxing_food_after_dinner 16→18→19→20**: pick tupperware → open fridge → place in fridge → close fridge | `grasped(tupperware)` → `open(fridge)` → `inside(tupperware, fridge) ∧ ¬grasped` → `¬open(fridge)` (goal) | 195/200 | The anchor's canonical example; the fridge is opened while holding |
| **put_together_a_basic_pruning_kit 1→3→5** (and 7→9→11) | `open(toolbox)` → `grasped(shears)` → `inside(shears, toolbox) ∧ ¬grasped` → … → `¬open(toolbox)` (goal) | 200/200 | Every object is a single in-scope instance |
| **store_honey 13→15→16→17**: pick jar → open drawer → place in cabinet → close drawer | `grasped(jar)` → `open(cabinet)` → `inside(jar, cabinet) ∧ ¬grasped` → `¬open(cabinet)` (tidy) | 199/200 | Bind "cabinet" to the single in-scope `bottom_cabinet_slgzfc_0` (11 cabinets in the scene) |
| **collecting_aluminum_cans 1→3→5→6** | `grasped(can_a)` → `grasped(can_b)` → `inside(can_a, ice_bucket) ∧ ¬grasped` → `inside(can_b, …)` | 198/200 | Bimanual; identity by held-at-start; most prior data (sequencer, StateReplanner) |
| rearrange_your_room 11→13 | `grasped(tissue_dispenser)` → `ontop(tissue_dispenser, nightstand) ∧ ¬grasped` | 200/200 | Only clean `ontop` pair in this set besides the wheelbarrow (74: 7→9) |

**Use with care (secondary).**
- store_batteries: cabinet binding between 2 in-scope cabinets.
- rearrange pillows: `forpairs`, one per bed.
- carrying_out chair: specific floor `floor.n.01_2`, plus exploratory nextto.
- store_honey and boxing staging placements.

**Exclude.** All `move to` phases, pour, push, the chair obstacle phases, out-of-scope access articulations, and the stacking placements.

## 5. What remains unverified

1. **Physical satisfaction per demo phase.**
   - Needs contact-enabled replay of the 9 tasks' demos with a predicate trace at phase boundaries.
   - The team has a validated path: `astra_phase/validate_demo_detectors.py --fast`, physics-stepped at 10 Hz, v3.9.3.
   - Its reviewed results cover held-out demos (x0198/x0199) of the new-50 tasks: 425 of 559 manipulation phases confirmed and 118 unbound (v7). The per-phase outputs are only on `/mnt/nvme` / GCS, not on koa.
   - Obtaining those files would fill the support column with physics, not annotation agreement, without any new replay.
2. **Start values of `open` for multi-part cabinets.** Is any part already ajar at phase start, which would make the transition F→T false?
3. **Inside for stacked dishes; inside vs ontop for plates in a sink** (the BDDL goal says ontop).
4. **Whether the plan's source demo is typical** in durations as well as order. The plan's `dur_q*` columns come from all demos.
