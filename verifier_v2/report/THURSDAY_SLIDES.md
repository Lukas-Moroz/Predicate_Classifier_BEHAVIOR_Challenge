# Thursday checkpoint · predicate verification

## 1. Does the camera tell us whether the object is open?

On the full OPEN v2 benchmark, frozen SigLIP base beat elapsed time on **23 of 24 left-out tasks**. Mean strict balanced accuracy was **.879** versus **.567** for elapsed time. Mean AUROC was **.939**. Crops come from simulator localization. [Figure A](figs/a_open_v2_per_task_v2.png) · [Strict OPEN v2 results](../model/experiments/strict_threshold/open_v2/results_open_v2.json)

## 2. What the benchmark tests

Each leave-one-task-out fold trains on the other tasks and chooses its decision threshold from the other folds. Simulator state supplies the physical label at the aligned frame. The reserved one-time evaluation is a separate stage. [OPEN v2 design](../model/experiments/open_v2_loto/DESIGN.md)

## 3. A larger encoder falls short of the OPEN v2 improvement rule

On OPEN v2, the fixed-config so400m comparison gained **+.003** strict balanced accuracy and won **14/24** folds. The pre-registered rule required **+.010** and **16/24**. On the separate matched v3_joint ablation, the larger encoder often improved AUROC. [OPEN v2 size verdict](VERDICT.md) · [Size ablation](size_ablation.md)

## 4. Fine-tuning improves OPEN

Last four encoder layers, learning rate 1e−5, one epoch. On the OPEN v2 subset, strict balanced accuracy rose from **.869 to .905**, a **+.035** paired gain before rounding. On the harder five-task OPEN set, it rose from **.578 to .752**, a **+.174** gain. The harder set’s frozen comparator is the OPEN-only head. [OPEN v2 strict fine-tune results](../model/experiments/strict_threshold/finetune_v2/results_finetune_v2.json) · [Harder-set fine-tune results](../model/experiments/finetune_v2/results/main/RESULTS.md)

## 5. Calibration and grounding limit decisions

On the v3_joint benchmark, so400m OPEN reached AUROC **.886** and strict balanced accuracy **.679**. Under the strict threshold it beat elapsed time in **3 of 5** folds, short of the four required. Show the spread of per-task thresholds and compare simulator crops with OWLv2 crops. [Figure C](figs/c_threshold_spread_open.png) · [Figure D](figs/d_oracle_vs_detector.png) · [Strict results](../model/experiments/strict_threshold/results.json)

## 6. The verifier in shadow mode · EXPLORATORY

Across the 85-episode shadow set, trash INSIDE went from **.706 to .662 AUROC** and **11.3% to 7.8% true-positive rate** when switching from simulator to detector crops. False-positive rate rose from **2.3% to 2.7%**. Radio had only 15 positive frames. [Six-second clip](talk_media_dec03/trash-placement-6s.mp4) · [Stills](talk_media_dec03/trash-placement-stills.png) · [Rollout one-pager](ROLLOUTS_ONE_PAGE.md)

## 7. Scale the data pipeline to 100 tasks

Expand OPEN episodes and categories, add joint/state labels, and validate archived-asset replay for spatial predicates. Merge validated pools, compare base and so400m with strict LOTO, and evaluate the last-four-layer fine-tune recipe. Use offline rollouts to study agreement, latency, and early stopping. [Coverage inventory](../coverage/INVENTORY.md) · [Expansion plan](../CODEX_NEXT.md)
