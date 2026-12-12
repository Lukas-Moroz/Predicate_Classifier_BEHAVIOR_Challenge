# Visual Verification of Physical Task Outcomes from Simulator State

## Abstract

Robots executing long-horizon household tasks need to determine whether their actions achieved the intended physical outcome. We study whether simulator-derived labels can train a visual verifier for object-specific predicates such as whether a cabinet is open or a can is inside a bin. Using BEHAVIOR-1K demonstrations, we align recorded simulator state to robot-camera observations and train lightweight SigLIP heads to predict grounded predicates. On 24 leave-one-task-out OPEN folds with simulator-projected object crops, the frozen base encoder achieves .879 balanced accuracy with thresholds calibrated on other tasks, compared with .567 for elapsed time. The model has mean AUROC .939 and outperforms elapsed time on 23 folds. Fine-tuning the last four vision layers improves OPEN in two development comparisons. In an exploratory study of 85 recorded policy rollouts, detector crops reduce trash INSIDE recall from 11.3% to 7.8% at the tested operating point. Across the 84 rollouts with complete modeled goals, neither crop source yields a valid first completion under either tested stopping rule. These results establish visual recognition under supplied localization and show where grounding, calibration, and temporal errors limit its use for completion decisions.

## 1. Introduction

Household robot tasks consist of actions whose intended physical effects can be stated precisely. A robot may move its gripper to a fridge and pull, yet leave the door closed. It may reach a bin while still holding the item at its rim. A model that estimates how far execution has progressed can advance in either case. A physical-state verifier asks a different question about the specific object and condition that should hold at that moment.

BEHAVIOR-1K provides household task definitions and a simulator with access to articulation, poses, object state, and contact information. The BEHAVIOR Domain Definition Language (BDDL) supplies predicates that turn these quantities into object-specific conditions. We use this privileged information to produce supervision from recorded demonstrations. We ask how well a visual predicate estimate transfers across tasks and whether the same kind of estimate could support decisions during policy execution. [BEHAVIOR-1K](https://arxiv.org/abs/2403.09227) · [Research specification](../../RESEARCH_ANCHOR_V2.md)

### Related work

LIV learns language- and image-conditioned value representations that supply dense visual rewards. RoboVQA includes success questions within a broader set of high-level reasoning tasks over robot video. The present study uses explicit simulator predicates as supervision for object-specific truth judgments and measures how errors in those judgments propagate to completion decisions. We use OWLv2 as a source of candidate boxes for the paired crop comparison. [LIV](https://proceedings.mlr.press/v202/ma23b.html) · [RoboVQA](https://robovqa.github.io/) · [OWLv2](https://arxiv.org/abs/2306.09683)

## 2. Data and labels

The challenge inventory covers 100 tasks across seven simulated scenes. INSIDE appears in the BDDL goals of 54 tasks, ONTOP in 40, OPEN in 22, and TOGGLED_ON in seven. OPEN can also occur in intermediate skills, so its development dataset includes tasks whose final goal has no OPEN atom. The inventory measures available supervision and should be read separately from completed labeled datasets. [Task inventory](../coverage/INVENTORY.md) · [Task-level table](../coverage/INVENTORY.csv)

For OPEN, we apply the simulator predicate rule to recorded joint positions and versioned joint limits. The aligned label uses raw state row f−2 for published frame f in the audited demonstration pipeline. We project object bounds into the camera image and crop before encoder resizing. Toggled state can be read from the serialized object state. Spatial labels require the correct object geometry and poses. Contact-dependent relations require contact-enabled replay with the recorded asset version. Asset hashes and contact-sheet inspection provide checks before new categories enter the labeling pipeline. Preserve known simulator truth and carry visibility, occlusion, ambiguity, and near-threshold status as separate fields. [OPEN data audit](../data_open_v2/DATA_REPORT.md) · [State data audit](../data_state/DATA_REPORT.md) · [Label and split protocol](../jobs/DESIGN.md)

A subsequent state-label batch covers seven development tasks and 160 task–predicate–episode entries. The audited outputs contain 136,141 rows, of which 131,497 are in the development training and validation pool. Task 47 yielded zero positive FROZEN frames over 20 episodes, illustrating why task and episode counts alone do not establish two-class support. These batch counts describe available labels. The OPEN and rollout metrics below use their earlier fixed pools. [State-batch coverage](paper_coverage/state-batch.csv)

The OPEN v2 snapshot has 389,898 rows across 28 tasks. The headline evaluation uses 248,011 eligible rows over 24 development tasks. Its four reserved tasks and the separate test-episode split are excluded from the reported cross-validation. The development pool represents three scenes, each shared between a left-out task and other tasks. [OPEN dataset and evaluation design](../model/experiments/open_v2_loto/DESIGN.md)

## 3. Verifier and evaluation

We represent a predicate with a grounded natural-language query, for example “the fridge is open,” and encode the query and the robot-camera crop with SigLIP. A small MLP predicts whether the condition holds. The selected OPEN head also receives the encoder’s zero-shot similarities for open and closed queries. The frozen comparison uses the same crop processing, tasks, and selected base-head configuration for SigLIP base and so400m. The fine-tuning experiments update the final four vision layers. [Architecture](talk_media_dec03/predicate-verifier.svg) · [SigLIP](https://arxiv.org/abs/2303.15343) · [Fixed encoder comparison](../model/experiments/open_v2_so400m/DESIGN.md)

The main experiment leaves out a complete development task in each fold. We report macro mean task AUROC and balanced accuracy, the mean of sensitivity and specificity. In the strict threshold reanalysis, we fit the decision threshold using out-of-fold logits from the other development tasks. We apply the same convention to the elapsed-time baseline. The calibration scores for other tasks come from fold models that may have trained on the target task. The configuration also came from pooled development cross-validation. The reported values therefore retain selection and calibration dependence across folds. [Methodology audit](PAPER_METHODOLOGY_AUDIT.md) A separate one-time reserved-task protocol is required for the final generalization claim. [Strict OPEN results](../model/experiments/strict_threshold/open_v2/results_open_v2.json) · [Reserved OPEN protocol](../model/experiments/open_v2_heldout/PROTOCOL.md)

## 4. Development-task results

| Comparison | Tasks and split | Frozen or baseline balanced accuracy | Model balanced accuracy | Model AUROC |
|---|---|---:|---:|---:|
| Frozen base OPEN vs elapsed time | 24-task OPEN v2, leave one task out | .567 | .879 | .939 |
| Frozen so400m OPEN vs frozen base | Same folds and fixed head configuration | .879 | .882 | .944 |
| Fine-tuned vs frozen OPEN v2 subset | 24 tasks, four task-grouped folds | .869 | .905 | .966 |
| Fine-tuned vs frozen harder OPEN | Five tasks, leave one task out | .578 | .752 | .874 |

The OPEN probe beats elapsed time on 23 of 24 left-out tasks. One exception is the upper cabinet task, where the probe scores .503 and elapsed time .662. The larger encoder gains .003 strict balanced accuracy and wins 14 folds. It falls below the pre-registered requirements of .010 and 16 folds, despite a .005 AUROC gain. [Per-task OPEN result](figs/a_open_v2_per_task_v2.png) · [Strict OPEN metrics](../model/experiments/strict_threshold/open_v2/results_open_v2.json) · [Encoder-size verdict](VERDICT.md)

The paired fine-tuning gain is .035 on the frame-subsampled OPEN v2 development set, with a task-bootstrap 95% interval [.022, .051]. On the separate harder set, the gain is .174, with an interval [.073, .288] over five tasks. The fine-tuned harder-set model scores .752 compared with .601 for elapsed time and wins four of five tasks. The corresponding interval for the gap to elapsed time crosses zero. The harder-set frozen comparator uses an OPEN-only head. Its result should be reported within that comparison. [OPEN v2 fine-tuning reanalysis](../model/experiments/strict_threshold/RESULTS.md) · [Harder-set results](../model/experiments/finetune_v2/results/main/RESULTS.md)

On the joint development benchmark, the selected so400m model attains AUROC .886 for harder OPEN, .774 for INSIDE and .856 for TOGGLED_ON. At strict thresholds, balanced accuracies are .679, .698 and .552 respectively. None clears the protocol’s combined mean-gap and fold-win criteria. This gap between ranking and thresholded performance is consequential for deployment, where deciding whether a predicate is currently true requires an operating point. [Joint strict reanalysis](../model/experiments/strict_threshold/RESULTS.md)

## 5. Shadow evaluation on recorded policy rollouts

We score 85 recorded π0.5 simulation episodes in shadow mode. The frozen joint head was fitted on demonstrations. We compare simulator-projected crops and open-vocabulary detector crops on the same 159,640 geometrically visible labeled rows. The detector uses image and query nouns and falls back to a full frame when no detection is returned. The paired analysis uses simulator-defined visibility for both crop sources, so it tests a crop substitution under common evaluation support. Threshold rule v2 was calibrated on development demonstration scores following observations from earlier rollout scoring. [π0.5](https://arxiv.org/abs/2504.16054) · [Crop pipeline](../rollout_eval/make_detector_table.py) · [Threshold rule](../rollout_eval/THRESHOLD_RULE_V2.md)

| Query | Episodes | Positive rows | AUROC, simulator → detector | FPR, simulator → detector | TPR, simulator → detector |
|---|---:|---:|---|---|---|
| Trash INSIDE | 39 | 11,313 | .706 → .662 | 2.3% → 2.7% | 11.3% → 7.8% |
| Radio TOGGLED_ON | 45 | 15 | .566 → .630 | 69.6% → 32.1% | 73.3% → 46.7% |

In the detector variant, all 43,140 trash steps with multiple scored can atoms supplied the same query and crop to those atoms. At 7,227 steps the simulator labels differed across those cans and the detector logits remained equal within 1e−6. This is a category-level crop comparison with an explicit instance-identification limit. [Instance audit](paper_rollout/instance_grounding.json)

The remaining pilot episode supplies no positive visible rows for fridge OPEN or INSIDE. Radio positives occur on the terminal step of successful episodes, severely limiting interpretation of positive-frame timing and ranking. [Paired frame metrics](../rollout_eval/SCORES_V3_oracle_v3_detector_v3.md) · [Summary](ROLLOUTS_ONE_PAGE.md)

### Goal agreement, latency, and candidate stopping

We analyze final goals for trash and radio, whose required predicates were all scored. Trash requires all three cans to be inside at the same step, and radio requires its ON atom. The logged terminal predicate conjunction agrees with simulator episode success on all 84 such episodes. We report an unknown prediction when missing observations prevent a definite goal decision. The fridge pilot’s modeled predicates omit two existential food-placement clauses, so its 85th rollout contributes to frame-level analysis only. [Offline analysis design](paper_rollout/DESIGN.md) · [Per-episode outputs](paper_rollout/results_v1/)

| Task and crops | Terminal TP / FP / TN / FN | Abstentions | First latch stop false / no stop | False latch stops on eventual successes |
|---|---|---:|---|---:|
| Trash, simulator | 1 / 0 / 30 / 0 | 8 | 2 / 37 | 1 of 1 |
| Trash, detector | 0 / 1 / 28 / 1 | 9 | 4 / 35 | 1 of 1 |
| Radio, simulator | 11 / 15 / 10 / 4 | 5 | 45 / 0 | 15 of 15 |
| Radio, detector | 7 / 7 / 18 / 8 | 5 | 41 / 4 | 12 of 15 |

Among 17 trash atom transitions into INSIDE, simulator and detector crops produced 8 and 10 new detections, respectively. The conditional median delay was 123 and 186 environment steps. Simulator crops were already positive before seven transitions, compared with three under detector crops. The remaining two and four transitions were missed. For radio, only one and three of 15 transitions were new detections, respectively. [Event and endpoint metrics](paper_rollout/results_v1/summary.json)

We simulate stopping at the first prediction that the complete goal is satisfied. Neither crop source gives a valid first stop across the 84 goal-covered episodes, with either the instantaneous rule or the tested temporal latch. With the latch, simulator and detector crops would stop while the goal was false on 47 and 45 episodes, including 16 and 13 eventual successes. Among episodes that actually failed, 37 and 36 never triggered the latch. These are outcomes of a retrospective stop-on-completion rule on the logged trajectory. Closed-loop interventions and failure-abort policies require separate evidence. [Stopping outcomes](paper_rollout/results_v1/summary.json) · [First-stop figure](paper_rollout/first-stop-outcomes.pdf)

## 6. Discussion and limitations

OPEN is visually informative when the target is grounded and the benchmark contains diverse positive and negative states. The harder transition-focused evaluation and the rollout operating point expose different demands. A door can appear open before it crosses the rule threshold. Another door can dominate the target crop. A can near a bin rim can produce a positive estimate while still outside, and a plausible terminal score can coexist with inaccurate earlier completion predictions. These errors matter because the first false completion can end an otherwise successful execution. [False inside prediction at the rim](figs/failures/latch_trash309_can3.jpg) · [Fridge referent error](figs/failures/latch_fridge301.jpg)

The current OPEN comparison uses simulator localization and development tasks from familiar scenes. The rollout study is observational and has one successful trash episode, 15 successful radio episodes, and one fridge pilot. Its crop comparison retains simulator-defined evaluation visibility. The 100-task inventory is broader than the available validated label pools, and matching recording assets remains an obstacle to scaling some OPEN and spatial predicates. Thermal, contact, and particle predicates also differ in what the camera can observe. These conditions limit claims about new environments, unassisted grounding, all-task coverage, and task completion improvements. [Coverage and asset constraints](../coverage/INVENTORY.md) · [Replay runbook](../jobs/PHASE2_RUNBOOK.md)

## 7. Conclusion

Simulator state can supervise a visual predicate verifier that beats a timing baseline on development tasks. The strongest evidence is for OPEN with supplied object localization, including a benefit from limited encoder fine-tuning. Grounding and threshold transfer remain important for relationship and state predicates. The shadow rollout results show that frame-level recognition and final-frame agreement can coexist with repeated premature completion signals, making decision-level evaluation necessary before using the verifier to control execution.
