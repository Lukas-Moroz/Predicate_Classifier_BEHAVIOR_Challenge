# BDDL goal-predicate coverage of the BEHAVIOR challenge tasks

**Question.** What is the smallest set of BDDL predicate *types* whose classifiers suffice to verify the
complete goals of ≥ 20 of the 100 challenge tasks? This is the scoping step for a small reusable visual
predicate classifier, as opposed to one phase classifier per task.

This is a static analysis of the BDDL files only. It does not run OmniGibson, use a GPU, or generate rollouts.

## Reproduce

```bash
predicate_classifier/bddl_predicate_coverage/run_analysis.sh               # writes results/
predicate_classifier/bddl_predicate_coverage/run_analysis.sh --overwrite   # regenerate
predicate_classifier/bddl_predicate_coverage/run_analysis.sh --proposed inside,ontop,open,covered --out-dir predicate_classifier/bddl_predicate_coverage/results_alt
```

The wrapper runs `analyze_predicate_coverage.py` in `behavior.sif` with
`/opt/conda/envs/behavior/bin/python`, `PYTHONPATH=bddl3` and `PYTHONNOUSERSITE=1`. It takes about 7 s on
CPU and needs no new dependencies. Outputs are byte-identical across runs and hash seeds; only
`run_metadata.json` carries a timestamp. Results below are from commit `c26ec0574`, with no tracked
changes to `bddl3/` or `task_data.json`.

**Inputs:**
- `docs/challenge/task_data.json`: 100 tasks.
- `bddl3/bddl/activity_definitions/<task>/problem0.bddl`: definition 0, which is what `BehaviorTask` and the
  evaluator load. Every task has exactly this one file.
- `domain_behavior-1k.bddl`: 26 predicates.

| File | Content |
|---|---|
| `results/predicate_frequency.csv` | All 26 domain predicates, ranked by #tasks, then +templates, then −templates, then arity. Also grounded counts, negative-only tasks, task IDs. |
| `results/task_predicate_matrix.csv` | 100 tasks × 26 predicates. Cell = number of lifted templates of that type. |
| `results/task_details.json` | Per task: predicate types and arities, ± templates, grounded atoms, operators, logical alternatives, flags, goal s-expressions, every template with argument categories. |
| `results/best_combinations.csv` | Top 15 sets per size k = 1..6, ranked by syntactic and by logical coverage, plus every set at the smallest k reaching 20, plus the proposed set. |
| `results/parse_errors.csv` | Parse, compile and validation issues. The header is always written. |
| `results/all_combinations.csv` | Counts for all 14,892 sets of size 1–6. |
| `results/proposed_set_evaluation.json` | Detailed Task 5 analysis. |
| `results/summary.txt` | The terminal summary. |
| `results/run_metadata.json` | Provenance: commit, SHA-256 of inputs and script, Python version. |

## Method

### How the parser represents goals

Taken from `parsing.py` and `condition_evaluation.py`:

- **Top level.** `parse_problem(task, 0, "behavior-1k")` returns the goal as a list of top-level conjuncts:
  it strips the outer `(and …)`. Each conjunct is an arbitrarily nested list. Tokens are lowercased and
  `;` comments are removed.
- **Node shapes:**
  - atom: `[pred, arg, …]`
  - `['not', e]`
  - `['and'|'or', e…]`
  - `['imply', a, b]`
  - `['forall'|'exists', ['?x','-',cat], body]`
  - `['forn', [N], decl, body]`
  - `['forpairs', decl1, decl2, body]`
  - `['fornpairs', [N], decl1, decl2, body]`
- **Evaluator semantics** (the evaluator is what the analysis follows):
  - `forn` means **exactly** N (`sum == N`).
  - `forpairs` means every row and column of the pair matrix has a true entry, of size min(|A|,|B|).
  - `fornpairs` means at least N.
  - `imply` means ¬a ∨ b.
  - Quantifiers range only over the declared `:objects` of exactly that category. There is no hypernym
    expansion.

### Units counted

- **Predicate type:** a predicate name. Repeated use within a task counts once.
- **Template:** one atom node in the lifted goal tree. For example, `(inside ?can ?ashcan_1)` under a
  `forall` is one template.
- **Grounded atom:** a predicate leaf after compiling the goal with the official
  `bddl.activity.get_goal_conditions(…, generate_ground_options=False)`. This is what a classifier would be
  queried on. The analysis reports both leaves (860) and distinct atoms (830).
- **Polarity:** `−` if the atom is under an odd number of `not`s (or in an `imply` antecedent).

### Coverage of a predicate set S

- **Full (syntactic):** every type in the goal is in S, so the goal can be evaluated exactly.
- **Partial:** S overlaps the task's types but does not fully cover them syntactically. This includes
  tasks that are logically covered.
- **Full (logical):** the goal is pushed to negation normal form, and the minimal type sets ("alternatives")
  from which a sound sufficient condition can be built are computed:
  - conjunction takes the product of its children's sets;
  - disjunction takes their union;
  - an atom needs its own type in either polarity;
  - quantifiers follow the evaluator semantics above.

  A task is logically covered if some alternative ⊆ S. With S-classifiers alone, the verifier never accepts
  a failed episode, but it may reject a success reached through a branch that needs other predicates.
- **Template coverage %:** templates whose type ∈ S, divided by all 358 templates, pooled over tasks. The
  mean of per-task fractions is also reported.

The search is exhaustive over the 15 predicates that appear in at least one goal. Sets containing an unused
predicate are dominated, so they are skipped.

**Validation.** Every atom is checked against the domain predicates and their arity. Every argument must
resolve to a declared instance or a bound variable, and every quantifier category must be declared. The
compiled grounded predicates must match the lifted ones. The raw `(:goal …)` tokens are re-scanned to find
clauses that `parse_problem` drops.

**Cross-checks:**
- Raw-text regex predicate sets equal the parsed sets for 99/100 tasks. The exception is the truncation
  below.
- Recomputing coverage from the matrix CSV by brute force gives the same numbers.
- The earlier `predicate_classifier/bddl_goal_analysis/analyze_goal_predicates.py` gives identical
  frequencies, template counts, distinct grounded atoms (830) and syntactic coverage at every k. Its
  logical counts are 1 higher at k ≥ 5 because it treats `forn` as monotone (see the `forn` assumption
  below).

## Results

### Parsing (`parse_errors.csv`)

- **100/100 parse and compile.** There are no hard failures.
- **One silent truncation: `loading_the_car`.** Its file is `(:goal (and …) (not (open ?car.n.01_1)))`.
  `parse_problem` keeps only `group[1]`, so the evaluator never checks "close the trunk", even though the
  instruction asks for it. The task is analysed as the evaluator sees it, needing only `inside`. Enforcing
  the clause changes `{inside}` from 19 to 18 tasks and `{inside, ontop}` from 33 to 32. Sets that include
  `open` are unaffected.
- **14 warnings.** In 14 tasks, some goal arguments lack the `?` prefix (e.g. `tile.n.01_1`). This is
  harmless, because `Predicate` strips `?`.

### Goal structure

- **Flat goals.** 23 tasks are flat conjunctions of atoms.
- **Operators.** Inside the goal (not counting the stripped top-level `and`), tasks use:
  - `forall`: 54
  - `not`: 37
  - `exists`: 30
  - nested `and`: 19
  - `forpairs`: 8
  - `or`: 7
  - `forn`: 4
  - `imply` and `fornpairs`: never
- **Nested quantifiers.** 16 tasks have them.
- **Disjunctions.** Of the 7 tasks with `or`, only `putting_up_Christmas_decorations_inside` has a
  *type-level* disjunction (`nextto` ∨ `under` ∨ `touching`). The others only alternate objects, e.g.
  "touching any log", or which box is stacked on which.
- **`setting_mousetraps`.** Its `forn (2) … (or under nextto)` over 4 mousetraps requires the other two to
  be *neither*, so a sound verifier needs both `under` and `nextto`. Reading `forn` as "at least N" would
  make either one enough.
- **Size.** Goals use 1–5 predicate types; 44 tasks use only one. The median goal has 3 templates.

### Predicate frequency (15 of 26 predicates are used)

| # | predicate | arity | tasks | +templ | −templ | note |
|---|---|---|---|---|---|---|
| 1 | inside | 2 | 54 | 114 | 9 | |
| 2 | ontop | 2 | 40 | 81 | 0 | |
| 3 | open | 1 | 22 | 0 | 27 | **always negated**: "make sure it is closed" |
| 4 | nextto | 2 | 16 | 36 | 0 | |
| 5 | covered | 2 | 13 | 3 | 17 | mostly `not covered ?x dust/dirt/mud`; 11 tasks use nothing else |
| 6 | real | 1 | 9 | 21 | 3 | existence after slicing, dicing or cooking |
| 7 | toggled_on | 1 | 7 | 5 | 3 | |
| 8 | cooked | 1 | 6 | 7 | 0 | |
| 9–15 | contains 4, attached 4, under 4, touching 3, frozen 2, on_fire 1, filled 1 | | | | | |

Unused in challenge goals: `broken`, `draped`, `folded`, `future`, `grasped`, `hot`, `inroom`, `insource`,
`overlaid`, `saturated`, `unfolded`.

### Best sets per size

The best sets are nested: each optimum adds one predicate to the previous one.

| k | best set | full (syntactic) | full (logical) | partial | template cov. |
|---|---|---|---|---|---|
| 1 | inside | 19 | 19 | 35 | 34.4% |
| 2 | inside + ontop | **33** | 33 | 40 | 57.0% |
| 3 | inside + ontop + open | 47 | 47 | 28 | 64.5% |
| 4 | inside + ontop + open + covered | 59 | 59 | 27 | 70.1% |
| 5 | inside + ontop + open + covered + nextto | 68 | 69 | 21 | 80.2% |
| 6 | the k=5 set + toggled_on (tied with + cooked) | 73 | 74 | 18 | 82.4% |

**Smallest set covering ≥ 20 complete tasks: k = 2.** Nine pairs reach it, all of them containing `inside`.
The best is `{inside, ontop}` with 33 tasks, all pick-and-place rearrangement, across 7 scenes, 13 room
types and 87 object categories. `inside` alone verifies 19 complete tasks. Syntactic and logical rankings
agree for k ≤ 4.

### The proposed set {inside, ontop, nextto, open}

- **Coverage.**
  - 55 tasks fully covered (56 logically, adding `putting_up_Christmas_decorations_inside`).
  - 23 partially covered, 22 untouched.
  - 74.6% of all templates.
- **Rank.** 2nd of 1,365 four-predicate sets. Only `{inside, ontop, open, covered}` is higher, with 59.
- **Unique contribution** (tasks lost if the predicate were removed):
  - `inside`: 45
  - `ontop`: 26
  - `open`: 15
  - `nextto`: 8 — `setting_the_table`, `set_up_a_coffee_station_in_your_kitchen`,
    `setup_a_bar_for_a_cocktail_party`, `laying_tile_floors`, `hiding_Easter_eggs`, `tidying_bedroom`,
    `unloading_the_car`, `putting_away_Halloween_decorations`
- **Families.** 40 pure rearrangement tasks: storing, tidying, sorting, packing, disposing, setting tables
  and bars. 15 rearrangement + articulation tasks, which put things in a fridge, cabinet or car and then
  close it.
- **Diversity.**
  - All 7 challenge scenes and all 15 room types.
  - 144 of the 232 goal object categories.
  - 47 receptacle categories, most often cabinet, floor, ashcan, fridge, bookcase, coffee table and sink.
  - 31 of the 55 tasks compose ≥ 2 predicate types, and 17 include negation.
- **Polarity caveat.** `open` appears only negated in goals: the target state is always "closed". A binary
  classifier still needs open examples, but they will come from mid-episode states.
- **Not covered:**
  - thermal: `cooked` (5 tasks blocked), `frozen` (2)
  - device: `toggled_on` (5)
  - transformation: `real` (6)
  - cleaning: `covered` (2 partial + 11 untouched)
  - fine contact: `under` (4), `touching` (2)

**Alternatives.** Each row is a candidate set, followed by the number of tasks it fully covers.

| Set | full | ≥2-type tasks | single-template tasks | object cats | receptacle cats |
|---|---|---|---|---|---|
| **inside+ontop+nextto+open** (proposed) | 55 | **31** | 10 | **144** | **47** |
| inside+ontop+open+covered | **59** | 25 | 18 | 136 | 35 |
| inside+ontop+open+cooked | 52 | 28 | 11 | 131 | 40 |
| inside+ontop+open+real | 51 | 27 | 10 | 130 | 36 |
| inside+ontop+nextto+open+covered (k=5 optimum) | 68 | 33 | 18 | 162 | 49 |

- **Swapping `nextto` for `covered`** gains 4 tasks. Most of the added tasks are one-atom cleaning goals
  such as `not covered ?x dust`: they are single-step, non-compositional, and a different visual problem
  (particles on a surface rather than an object relation). It also loses the arrangement tasks.
- **For compositional, long-horizon verification**, the proposed set is the stronger 4-set.
- **If a 5th predicate is acceptable:**
  - `covered` gives +13 tasks, to 68. This is the k=5 optimum.
  - `cooked` or `toggled_on` gives +5 each. These are the cheapest additions that bring a new compositional
    family (thermal or device steps chained with placement).
  - `under` would complete 3 partial tasks.

## Assumptions and limitations

1. **The evaluator's view is the ground truth.** Goals are analysed as `parse_problem` returns them, so
   `loading_the_car` is analysed without its dropped clause. `forn` uses the evaluator's exactly-N semantics.
   Under the "at least N" reading, only `setting_mousetraps` changes: proposed logical coverage goes from
   56 to 57. Both alternatives are stored in `task_details.json`.
2. **Only definition 0 is used.** Other `problemN.bddl` files do not exist for these tasks, and object
   counts (grounded atoms) come from its `:objects`.
3. **Static BDDL describes final states only.** It has no temporal order, phases, or intermediate subgoals.
   Coverage here means the *final-state* goal can be checked, not that phase progress can be tracked.
   Phase structure would have to come from demonstrations or instructions.
4. **Symbolic coverage is not visual feasibility.**
   - `nextto`, `ontop` and `inside` are geometric heuristics in OmniGibson, and their labels may not match
     what is visually judgeable.
   - `covered` involves particles, and `real` is existence (closer to detection than to a relation).
   - Small or occluded objects, and objects inside closed containers, are not modelled here.
5. **Logical coverage is sound but incomplete.** A logically covered task may be judged a failure if it was
   solved through an unmodelled branch. This affects 1 task for the proposed set.
6. **The task-family labels are heuristic.** They come from goal predicate types (`FAMILY_RULES` in the
   script), so they are partly circular with the coverage result. Use the object, receptacle and scene
   counts for diversity.
7. **Only goals are analysed.** `:init` predicates (e.g. `inroom`) are not, so environment diversity
   reflects `task_data.json` scenes and rooms plus goal objects.
