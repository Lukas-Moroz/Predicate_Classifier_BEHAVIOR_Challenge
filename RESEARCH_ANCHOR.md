# BEHAVIOR-1K: BDDL Predicate-Based Physical State Verification
## Research Anchor and Implementation Roadmap — v1.0
**Date:** November 29, 2026

**Immediate objective:** Have a technically valid first frozen-SigLIP predicate model training on KOA tonight, while completing the preliminary research audits needed to justify the full experiment.

---

# 1. Research objective

## Central research question

Can a robot use visual estimates of grounded BDDL predicates to verify the physical outcomes of its current task phase, rather than relying primarily on predicted sequence position or phase completion?

The motivation comes from the 2025 BEHAVIOR winning system.

That system used a System 2 stage tracker, temporal voting, and stage information fed back into the VLA. However, its stages were tied to demonstration progress rather than explicit verification of physical outcomes.

Our proposed improvement is to learn a task-independent representation of physical state using simulator-generated supervision.

For example:

| Current phase | Expected physical condition |
|---|---|
| Open cabinet | `open(cabinet)` |
| Pick up mug | `grasped(mug)` — oracle-only initially |
| Place mug inside cabinet | `inside(mug, cabinet)` |
| Place mug on table | `ontop(mug, table)` |
| Close cabinet | `not open(cabinet)` |

The system does not need to understand the entire task again. It needs to understand whether the physical outcome associated with the current phase has occurred.

## Three research questions

**RQ1 — Perception:** Can we learn to recognize grounded physical predicates from ordinary robot observations using privileged simulator labels during training?

**RQ2 — Verification:** Can these predicates determine whether a phase's expected physical postcondition has been satisfied more reliably than existing phase tracking?

**RQ3 — Utility:** Does using predicate estimates to control phase advancement improve subsequent phase execution and short-chain completion?

The project is primarily about perception and execution monitoring, with a controlled robotics experiment to establish whether the perception actually matters.

A negative result is acceptable. We do not need to demonstrate a full BEHAVIOR leaderboard improvement to complete a legitimate research cycle.

---

# 2. System architecture

Keep the classifier, tracker, and planner separate.

### A. Phase-to-predicate mapping

Input:
- Current task.
- Existing phase prompt.
- Annotated objects.
- Relevant BDDL definitions.

Output: one or two expected physical postconditions for that phase.

Example:

`Place the mug inside the cabinet`

becomes:

`inside(mug, cabinet) = True`

The mapping should use the actual phase sequence issued by the planner, not assume that all demonstrations follow identical ordering.

Some phases, particularly navigation, may not have a useful BDDL postcondition. They should continue using the existing advancement mechanism.

### B. Predicate perception

Input:
- Head and wrist RGB observations.
- Depth where useful.
- Grounded object queries.

Output:
- Predicate probability.
- True / false / cannot tell.
- Confidence.

Training labels come from simulator state and the exact BDDL predicate implementations.

Simulator information is permitted during training, but not at runtime.

### C. Temporal tracker

Initially use a simple approach:
- Aggregate predictions over approximately one second.
- Require consistent evidence before confirming a condition.
- Remember previously verified facts.
- Return cannot tell when an object is occluded or insufficiently visible.

Example: verify that a mug is inside a cabinet while visible. Once confirmed, remember that fact after the cabinet closes. Do not train the model to hallucinate the mug's location through an opaque door.

No GRU or large temporal transformer initially.

### D. Phase advancement gate

At a phase boundary:

1. Check the expected postcondition.
2. If true, advance.
3. If false, hold the current phase for one additional execution window.
4. After that window, advance anyway to preserve the existing time-limit behavior.
5. If the predicate cannot be evaluated, fall back to the existing timer.

No new recovery controller or targeted retry action in this initial study.

---

# 3. Locked predicate vocabulary

There are two different predicate sets for two different experiments.

| Predicate | Stage 1 oracle | Stage 2 learned model | Role |
|---|---|---|---|
| `open` | Yes | Yes — first | Articulation state |
| `inside` | Yes | Yes | Object-container relationship |
| `ontop` | Yes | Yes | Object-surface relationship |
| `grasped` | Yes | Deferred | Pick checkpoint, simulator state only |
| `nextto` | Exploratory | Deferred | Additional geometric predicate |

Important distinction:

`grasped` is not a BDDL domain predicate. It is a separate simulator grasp-state check. It belongs in the oracle experiment because picking is a major failure category, but it must not replace the original BDDL predicate-learning objective.

`nextto` remains available for label-generation experiments, but it is not a priority for model training.

## Why these predicates?

The completed BDDL coverage audit established:

- 100/100 challenge tasks parse.
- `inside` occurs in 54 tasks.
- `ontop` occurs in 40.
- `open` occurs in 22.
- `nextto` occurs in 16.

The coverage audit justified investigating these predicates, but coverage alone does not determine their research value.

The final selection is based on observability, usefulness at phase boundaries, and whether the predicate represents a meaningful physical outcome.

---

# 4. What we have already completed

This section is important. Do not redo completed work unless new evidence contradicts it.

## 4.1 BDDL coverage audit

Location:

`predicate_classifier/bddl_predicate_coverage/`

Completed:
- Parsed all 100 challenge tasks.
- Extracted goal predicates.
- Computed predicate frequencies.
- Compared combinations of predicates.
- Identified parsing inconsistencies and the `loading_the_car` issue.
- Verified deterministic output across hash seeds.

Use this as the vocabulary-selection foundation.

## 4.2 Predicate implementation audit

Location:

`predicate_classifier/predicate_implementation_audit/`

Completed:
- Inspected actual OmniGibson predicate implementations.
- Examined `open`, `inside`, `ontop`, and `nextto`.
- Identified their geometric and simulator-state requirements.
- Investigated version differences between 3.9.2 and 3.9.3.
- Identified contact-related problems in replay.

Important:
- `open` uses a joint-range threshold.
- `inside` uses the object's bounding-box center relative to the annotated cavity.
- `ontop` depends on contact and geometric conditions.
- Official replay configurations that disable contacts cannot be trusted for contact-dependent labels.

Before generating the final dataset, pin the evaluator implementation and validate labels against the correct recording/runtime version.

## 4.3 Grasp implementation audit

Location:

`predicate_classifier/grasp_mechanics_audit/`

Completed:
- Inspected assisted-grasp mechanics.
- Located the simulator's grasp-state interface.
- Identified the distinction between attachment, finger position, and object identity.
- Identified missing grasp-state information in older recordings.
- Investigated proprioception dimensions and controller behavior.

This work is preserved for Stage 1 and a possible later extension.

## 4.4 Grasp recording inventory

Location:

`predicate_classifier/grasp_marker_inventory/`

Completed:
- Inventoried 20,000 demonstrations across 100 tasks.
- Validated manifests and checkpoint integrity.
- Identified differences between original and new recording cohorts.
- Investigated raw action/state and published-frame alignment.

Important limitation: this is primarily a grasp-marker inventory. Its alignment findings must not be assumed to establish synchronization for every BDDL predicate.

## 4.5 Research-gap audit

Location:

`predicate_classifier/research_gap_audit/`

Documents:
- `existing_vs_proposed.md`
- `integration_gap.md`
- `unresolved_grasp_questions.md`
- `minimal_experiment.md`

Completed:
- Compared the proposed verifier with existing recovery mechanisms.
- Identified the existing phase advancement and end-of-phase mechanisms.
- Located possible integration points.
- Identified control and evaluation confounds.

The main conclusion remains that the proposal adds outcome-conditioned phase advancement, not another phase recognizer.

## 4.6 Cabinet OPEN training pilot

Location:

`predicate_classifier/predicate_training_pilot/`

This is our first concrete predicate dataset.

Completed:
- Extracted simulator-derived cabinet joint labels.
- Compared labels against BDDL semantics.
- Investigated joint limits and asset differences.
- Audited image/state alignment.
- Corrected the preferred dataset alignment to frame minus two.
- Created whole-episode train/validation/test splits.
- Investigated visibility and task-phase confounds.
- Created phase-only and elapsed-time baselines.
- Built a CNN training pipeline.
- Ran CPU smoke tests and evaluation.

Current evidence:
- Ten episodes from one task and one scene.
- 6/1/3 episode split.
- 146 uncertain frames flagged.
- Approximately 76% of frames show the target cabinet clearly.
- Phase information is highly predictive.
- The initial CNN failed to demonstrate useful visual predicate recognition.

**Conclusion:** This is a data-pipeline pilot, not evidence that the final predicate classifier works.

Do not simply train the same CNN for longer and call that progress.

## 4.7 KOA GPU infrastructure

Verified:
- GPU preflight job `15668772` passed.
- Quadro RTX 5000 with 16 GiB VRAM was visible.
- PyTorch detected CUDA.
- CUDA tensor operations succeeded.
- The original GPU training job `15668818` failed in the backward pass under strict deterministic mode.
- Fixed pooling was subsequently tested on CPU, including a complete optimizer update.

Still required:
- Actual CUDA forward pass.
- Actual CUDA backward pass.
- Actual optimizer update.
- Successful checkpoint creation.

No valid GPU training result exists yet.

---

# 5. Immediate research work: Stage 0

This must happen alongside the first training experiment.

## 5.1 Audit the previous oracle experiment

This is the highest-priority code investigation.

Relevant areas:
- `fleet/e2e/`
- `quest_teleop/auto_phase_oracle.py`
- `quest_teleop/phase_oracle.py`
- The relevant evaluator and planner configurations.

Answer these exact questions:

1. What signal caused the oracle to change the current phase label?
2. Was it actual privileged physical-state completion?
3. Did the oracle merely rewrite `obs["subtask"]`, or did it prevent the follower from advancing?
4. What happened if the expected condition was never achieved?
5. Was there a timeout fallback?
6. Did the robot receive another execution window?

The local AutoPhaseOracle audit found a privileged relabeling mechanism, not a phase-advancement gate. However, we must establish whether the `fleet/e2e/` experiment used the same mechanism.

The 394 oracle-label rollouts with zero completed tasks are important evidence, but they do not automatically establish that our proposed outcome-conditioned gate has already been tested.

**Deliverable:** A short report stating precisely what was previously tested and what remains new.

## 5.2 Build the phase-to-predicate mapping

Select 5–10 representative challenge tasks.

For every annotated phase, record:

| Field | Required information |
|---|---|
| Task | Task name and ID |
| Phase | Actual planner phase and prompt |
| Objects | Annotated object identities |
| Predicate | Expected BDDL condition |
| Arguments | Grounded object arguments |
| Desired value | True or false |
| Transition | Expected change from phase start to end |
| Support | Percentage of demonstrations supporting the mapping |
| Visibility | Whether the condition can be observed |
| Ambiguity | Whether multiple objects or interpretations exist |

Examples:

- Open door → `open(cabinet)`.
- Close door → `not open(cabinet)`.
- Place mug inside → `inside(mug, cabinet)`.
- Place mug on table → `ontop(mug, table)`.

Avoid incidental predicate changes involving unrelated objects.

Check composite conditions. For example, a mug can be geometrically inside a cabinet while still being held. The placement postcondition may therefore require both `inside(mug, cabinet)` and `not grasped(mug)`.

Use the actual planner's phase order. If demonstrations disagree substantially, restrict the initial experiment to consistent phase chains.

**Deliverable:** `phase_predicate_mapping.csv` and a short summary.

## 5.3 Audit the existing detector

At actual phase decision points, compare the end-of-phase detector against simulator ground truth.

Measure:
- Correct advancement.
- Premature advancement.
- Delayed advancement.
- Successful completion without advancement.
- Performance by skill type.

Check whether privileged phase-success labels already exist in the follower rollout records.

The published report gives useful reference numbers, but we need the underlying per-rollout data for our selected tasks.

## 5.4 Validate the training-data path

Before scaling:
- Confirm raw simulator state and image correspondence.
- Record the exact frame offset per recording source.
- Validate object identity.
- Check the exact predicate implementation.
- Verify visibility and occlusion.
- Use contact-enabled replay for `ontop`.
- Preserve uncertain samples as uncertain rather than silently converting them to negatives.

---

# 6. Stage 1: Oracle feasibility experiment

This establishes whether physical-state verification is useful before we invest heavily in visual learning.

## Experimental arms

| Arm | Advancement condition |
|---|---|
| A — Existing | End-of-phase detector and timer |
| B — Oracle | Ground-truth predicate checkpoint |
| C — Sham | Randomly matched holds at the oracle's measured hold rate |

Include `grasped` as an oracle-only checkpoint for pick phases.

All arms must have:
- Same follower checkpoint.
- Same prompts.
- Same observation wrapper.
- Same starting snapshots.
- Same maximum phase and chain time.
- Same execution budget.

Pair comparisons by restored simulator snapshot, not merely by random seed.

## Oracle behavior

If the expected predicate is true, advance.

If false, retain the current phase for one additional execution window, then advance.

Do not introduce a new recovery controller in this experiment.

The sham arm receives holds at random phases, matched to the oracle's hold rate and timing distribution.

## Experimental unit

Use short two-to-four-phase chains, not complete 100-task evaluations.

Example:

Open cabinet → pick mug → place mug inside → close cabinet.

## Metrics

**Primary outcomes:**
- Success of the next phase.
- Short-chain end-state success.

**Mechanism diagnostic:**
- Premature-advance rate for the non-oracle arms.

The oracle's premature-advance rate is zero by construction if it gates on that same predicate. Do not present that as an independent result.

**Secondary:**
- Time consumed.
- Delayed advancement.
- Predicate regressions.
- Abstention.
- Final BDDL conditions.

Full-task Q-score remains secondary.

## Interpretation

- Oracle beats sham: physical information matters beyond simply waiting.
- Oracle does not beat sham: the gate may not provide useful information.
- Oracle improves phase transitions but not chain success: downstream policy execution is likely the bottleneck.
- Oracle works but learned predictions do not: perception is the bottleneck.

Do not scale to hundreds of rollouts until a small pilot establishes variance and restore reliability.

---

# 7. Stage 2: Learned predicate recognition

This is the central model-building stage.

## Architecture

**Primary candidate: frozen SigLIP encoder with lightweight prediction heads.**

Compare:
1. Linear probe.
2. Small two-layer MLP.

Use the same SigLIP representation as the existing phase-classification pipeline wherever possible. This provides a fair comparison against the team's existing visual features.

Do not:
- Train a ViT from scratch.
- Fine-tune a large VLA.
- Train another CNN from scratch as the main approach.
- Assume SigLIP text embeddings automatically provide object-level spatial attention.

### For OPEN

Start with:
- Object-specific image crop.
- Frozen SigLIP embedding.
- Binary prediction head.
- Optional per-door auxiliary predictions.

The BDDL target is the cabinet's overall open state: either door being open satisfies the predicate.

Use the original image resolution to generate the crop before resizing to the encoder's input resolution.

### For INSIDE and ONTOP

These require object relationships, not simply image classification.

Investigate:
- Patch-level SigLIP features.
- Object-specific crops.
- Paired object representations.
- Relative geometry and depth features.
- A small MLP over structured object-pair features.

A geometric baseline using depth and oracle object masks should be included.

Oracle masks are an upper bound, not the headline runtime system.

### Grounding fairness

The final learned-versus-existing-detector comparison must use non-privileged object grounding.

Simulator-derived object crops and masks are permitted for an upper-bound experiment, but must be explicitly labeled as such.

The exact non-privileged grounding method can be selected after Stage 1.

## Training data

The primary unit should be observations around phase boundaries, not thousands of nearly identical frames.

Use:
- Multi-view observations from the final 1–2 seconds of a phase.
- Dense samples near predicate transitions.
- Sparse samples during stable states.
- Hard negatives from failed follower executions.
- Balanced sampling across tasks and object pairs.

Successful demonstrations are useful for initial training, but they are not sufficient for the final study.

Include follower rollouts and failed-phase snapshots as the pipeline develops.

## Splits

Minimum:
- Whole-episode separation.
- No frames from the same trajectory in multiple splits.

Research evaluation:
- Held-out tasks.
- Held-out object categories or predicate-category combinations.
- Separate reporting for familiar and unfamiliar object models.

The current cabinet pilot cannot establish cross-task generalization.

## Prediction output

Each query should return:

`predicate, object arguments, probability, visibility, confidence, decision`

The tracker can abstain when evidence is insufficient.

Calibrate thresholds on held-out tasks, accounting for the asymmetric cost of false advancement versus unnecessary waiting.

---

# 8. Tonight's implementation target

## What we should actually train

A first **frozen-SigLIP OPEN predicate probe**.

Use the corrected cabinet dataset as the initial engineering and perception pilot.

Recommended setup:

1. Use the existing ten-episode QC dataset.
2. Generate object-centered crops from the native-resolution images.
3. Use simulator-projected object boxes as privileged localization.
4. Explicitly label this as an oracle-grounding upper bound.
5. Extract frozen SigLIP features.
6. Train a linear probe and small MLP.
7. Compare against the existing CNN, majority, elapsed-time, and task-phase baselines.
8. Evaluate on the existing whole-episode split.

The neighboring closed cabinet is useful as a same-scene negative example, particularly during the same task phases.

Use the BDDL definition of overall cabinet `open`, with per-door labels only as auxiliary outputs.

The current 128×128 CNN results do not justify another full CNN run. Full-resolution object crops are a more appropriate next test, especially given the small visual change near the BDDL opening threshold.

**Important limitation:** This experiment tests whether a pretrained visual representation can recognize the predicate when object localization is supplied. It does not establish non-privileged grounding or generalization to unseen tasks.

If additional aligned episodes or object instances are immediately available, expand the dataset. Do not delay the first valid training run waiting for the entire 100-task dataset.

## GPU execution sequence

**Step 1 — Check scheduler state.**

Use `squeue` and `sacct` to check existing jobs, especially the two preflight submissions and failed training job. Avoid duplicate submissions.

**Step 2 — CUDA smoke.**

Verify:
- SigLIP loads inside the pinned container.
- CUDA forward pass works.
- Backward pass through the trainable head works.
- AdamW optimizer step succeeds.
- Checkpoint saves and reloads.

The existing CNN pooling fix is not proof that the SigLIP pipeline works on CUDA.

**Step 3 — Feature extraction.**

Precompute embeddings and save the exact encoder identifier, weight hash, image preprocessing, and dataset manifest.

**Step 4 — Training.**

Train the linear and MLP heads with a small controlled configuration. Use validation-based early stopping.

**Step 5 — Evaluation.**

Produce:
- Balanced accuracy.
- AUROC.
- Precision, recall, F1.
- Confusion matrices.
- Per-episode performance.
- Opening and closing event detection.
- Performance near the BDDL threshold.
- Comparison against task-phase and elapsed-time baselines.

Bootstrap uncertainty over episodes, not individual correlated frames.

**Tonight's definition of success:** A CUDA-verified frozen-SigLIP checkpoint, reproducible evaluation, and an honest comparison against the existing baselines.

This is an initial trained predicate model, not the final task-agnostic verifier.

---

# 9. Parallel work allocation

Do not let both agents modify the same files.

## Codex — Training and HPC

Own:
- Inspect the current training directory and corrected scripts.
- Verify the available SigLIP weights and encoder.
- Build the isolated SigLIP OPEN probe.
- Use the corrected QC data.
- Implement the CUDA smoke test.
- Submit one smoke job and one dependent training job.
- Produce checkpoint, metrics, and reproducibility information.

Do not modify previous audits or overwrite CNN results.

## Claude Code — Research and evidence audit

Own:
- Audit the prior AutoPhaseOracle and `fleet/e2e/` experiments.
- Establish what triggered phase changes and what happened on failure.
- Produce the 5–10 task phase-to-predicate mapping.
- Check whether follower rollout records contain privileged phase-success labels.
- Identify which phases and tasks are suitable for Stage 1.
- Report missing evidence and contradictions.

Do not build another model or modify Codex's training pipeline.

## Shared constraint

Both agents must use the same research question, predicate vocabulary, and evaluation definitions in this document.

---

# 10. Full roadmap after tonight

| Stage | Work | Completion criterion |
|---|---|---|
| 0 | Existing-work audit and phase mapping | Prior oracle mechanism understood; usable phase-to-predicate table |
| 1 | Oracle feasibility | Evidence that outcome-conditioned advancement helps or does not help |
| 2 | Learned predicate model | Frozen SigLIP predicts OPEN reliably at decision points |
| 3 | Relational predicates | INSIDE and ONTOP evaluated with object-pair features |
| 4 | Temporal tracking | Stable predictions, memory, and abstention |
| 5 | Closed-loop comparison | Learned verifier compared against oracle, sham, and existing detector |
| 6 | Generalization | Held-out tasks, object categories, and failure states |

No new VLA training is required.

No new task planner is required.

No new recovery controller is required for the initial study.

---

# 11. Explicit stop conditions

These prevent us from spending weeks on an unhelpful direction.

1. If the previous oracle experiment already implemented physical outcome-gated advancement, do not repeat it. Identify exactly what remains untested.
2. If the phase mapping cannot produce stable, grounded postconditions for a phase, do not force that phase into the classifier.
3. If oracle verification does not improve outcomes over matched-rate sham holds, do not scale the learned model into closed-loop control.
4. If SigLIP cannot beat phase-only prediction on meaningful held-out visual evaluations, investigate data quality and grounding before scaling the model.
5. If oracle grounding performs well but non-privileged grounding fails, the limitation is object grounding, not necessarily predicate recognition.
6. If predicate recognition succeeds but phase-chain outcomes do not improve, report the perception/control distinction rather than claiming a robotics improvement.

A negative result at any of these gates is a legitimate research finding.

---

# 12. Project rules going forward

These are the non-negotiable research constraints.

- The project remains focused on BDDL physical-state verification.
- The classifier predicts physical facts, not task stages.
- The tracker uses those facts to evaluate phase progress.
- The planner retains the existing task decomposition.
- Simulator state is privileged training supervision only.
- Runtime grounding must be non-privileged for headline results.
- `grasped` is an oracle-only extension in the first experiment.
- `nextto` is exploratory.
- The initial learned vocabulary is OPEN, followed by INSIDE and ONTOP.
- Temporal voting and state memory remain lightweight.
- No retry controller is introduced in the initial oracle comparison.
- Evaluation focuses on phase and short-chain outcomes, not full-task Q-score.
- All old audit outputs remain preserved.
- Every new result must record code version, data version, label source, split, model configuration, and execution command.

**The guiding principle: We are teaching the robot to verify what it has physically accomplished, not to guess how far through a demonstration it has progressed.**
