# Project recap: from predicate classifier to Best-of-K selection

This is the whole project as a story, for anyone writing part of the final report. Exact numbers are in
`02_RESULTS_FACTSHEET.md`. Numbers here are rounded, for orientation only.

## 1. One-paragraph summary

Robot policies such as π0.5 fail often on long household tasks. A cheap way to get more out of a fixed policy is to
run it several times and keep the best attempt. That only works if something can tell which attempt is best without
the simulator's success signal.

We trained a light visual classifier of task predicates on human demonstrations from BEHAVIOR-1K. It is frozen SigLIP
features plus a small MLP, and it answers questions such as "is the apple inside the lunch box?" on camera crops.
Summing its judgements gives an estimate of the benchmark's partial-progress score q.

On six household tasks, π0.5 made three attempts per scene (344 scored episodes). With object crops taken from
simulator poses, the classifier picked better attempts than chance on all five tasks whose goals are `inside`
relations. It raised the submitted attempt's q by about +0.09 to +0.18 and closed 59–100% of the gap to the best
attempt. The gain grows with the number of attempts.

Three things limit the result:
- An image-free rule that only checks 2D box geometry from the same simulator poses does as well.
- The classifier fails on a `toggled_on` task (radio).
- The frame rule we report was chosen after seeing the data.

With a real object detector (OWLv2) in place of simulator poses, at the threshold fixed in advance, the gain is no
longer distinguishable from 0. Localization, not predicate recognition, is the bottleneck.

## 2. Phases of the work

### Phase 1: a visual predicate verifier trained from simulator state (late Nov to 3 Dec 2026)
*Folder: `verifier_v2/` (model/, data_*/, grounding/, rollout_eval/, report/). Draft write-up:
`verifier_v2/report/REPORT_DRAFT.md`.*

**Idea.** BEHAVIOR-1K demonstrations record full simulator state. BDDL predicates (`open`, `inside`, `ontop`,
`toggled_on`, …) can be computed from that state on every frame. Each label is aligned to the camera frame (raw state
row f−2 for frame f) and paired with an object crop projected from simulator poses. This yields large, free,
per-frame labels for training a visual verifier.

**Model.** A frozen SigLIP image encoder (base, later so400m) and a text encoder embed the crop and a natural-language
query such as "the fridge is open". A small MLP head on top outputs a logit. Fine-tuning the last four vision layers
was also tried.

**Evaluation protocol.** Leave-one-task-out (LOTO): train on all tasks but one and test on that one.
- The pre-registered bar was "visually verified" = beats an elapsed-time baseline by ≥ 0.05 balanced accuracy on
  most folds.
- Thresholds were later re-chosen "strictly", from other tasks only.

**What happened.**
- **OPEN works under supplied localization.** On 24 LOTO folds with strict thresholds, balanced accuracy is about
  0.88 versus 0.57 for elapsed time; the model is ahead on 23/24 folds (AUROC about 0.94).
- **Fine-tuning helps OPEN.** On a harder OPEN set it gains about +0.17 over frozen features.
- **Under strict thresholds no other predicate passed.**
  - INSIDE, TOGGLED_ON and the harder OPEN set rank reasonably well (AUROC 0.77–0.89) but are poorly calibrated.
  - A threshold chosen on other tasks does not transfer.
  - This "ranking yes, calibration no" pattern recurs throughout the project.
- **Detector crops (OWLv2) lower accuracy.** They also cause instance confusion: the wrong cabinet, or identical cans
  sharing one crop.
- **Shadow-mode scoring of 85 π0.5 rollouts** (trash, radio, one fridge pilot) showed that the verifier cannot
  decide *when to stop*. A "stop at first predicted completion" rule fires falsely on most episodes.
- **Failure cases were inspected visually.**
  - A can held at the bin rim reads as "inside".
  - A different open door gets credited to the fridge.
  - The radio's on/off state is barely visible.

**Why it matters for the final report.** Phase 1 explains:
- why the final experiment asks a *ranking* question (which attempt is better?) rather than a *thresholded* one
  (is the task done now?);
- why localization was expected to be the bottleneck.

Use Phase 1 mainly as motivation and background. Its numbers come from earlier models and are **not** regenerated
by the frozen pipeline (see the fact sheet, section F).

### Phase 2: scaling labels to many tasks (2–6 Dec 2026)
*Folders: `verifier_v2/coverage/`, `verifier_v2/jobs/`, `verifier_v2/bestofk/labels/`.*

- The user widened the scope to every BEHAVIOR task: label every predicate that can be read from simulator state.
  - Inventory of 100 tasks: `inside` appears in 54 task goals, `ontop` in 40, `open` in 22, `toggled_on` in 7.
  - Fourteen tasks were reserved as held out and never used for training.
- A checkpoint classifier was fit on 32 development tasks (8 predicates), with its configuration selected by an
  all-task strict LOTO run.
- Because the Best-of-K tasks hinge on `inside`, `inside` labels were then built for every development task with an
  `inside` goal.
- Asset problem: for most tasks the 3D models used when the demos were recorded were never published.
  - The latest models (assets 3.9.0) were used instead, and every fallback was logged.
  - A validity check required every goal object to end inside a goal container on the demo's last frame. Tasks that
    failed were dropped.
- **Final classifier: 56 training tasks.** `inside` labels cover 40 of them.

### Phase 3: Best-of-K selection with π0.5 (6–10 Dec 2026)
*Folder: `verifier_v2/bestofk/`. Design: `bestofk/DESIGN.md`. Frozen outputs: `bestofk/final/`.*

**Question.** A policy gets K = 3 attempts per scene and must submit one. Can the classifier pick a better one than
chance?

**Arms.**
- **Random:** the mean true q of the K attempts.
- **Classifier:** the true q of the attempt with the highest *estimated* q (ties split evenly).
- **Perfect:** the best true q.
- **Headline metric:** Classifier − Random, and *gap closed* = (C − R)/(P − R).

**Score.** We use the evaluator's own partial-progress score:
- q = 1 on success;
- otherwise the best option's share of goal atoms that were false at reset and true at the end.

**Estimate.** The same formula, with each atom judged by the classifier on head-camera frames.

**Rollouts.**
- Policy: openpi-comet π0.5 `pi05-b1kpt50-cs32`, replanning every 32 steps.
- Scenes: BEHAVIOR challenge public_test instances 301–320.
- Lunch box, toys, trash and radio come first: they were the tasks where the policy makes partial progress.
- Sorting vegetables and collecting children's toys were added after piloting ten more `inside` tasks. They are the
  only two where the policy made any progress.

**Timeline of Phase 3.**
| Date | Step |
|---|---|
| 6 Dec | Design fixed. Pre-registered end rule: last 10 episode frames, unseen = unsatisfied. Primary encoder so400m. |
| 7 Dec | Batches 1–2 of rollouts (lunch box, toys, trash, radio). Oracle scoring. Visibility analysis shows the robot usually ends facing away, so the pre-registered rule leaves most atoms unseen. The proposed rule (last 10 *visible* frames, or the final frame if visible) is adopted, and the pre-registered rule is still reported. |
| 8 Dec | 4th attempt for lunch box and trash (K-curve). Toys extended from 10 to 20 scenes. Detector-crop scoring at the pre-chosen τ = 0.01. |
| 9 Dec | Sorting and collecting rollouts. Found and fixed the "option0-only" bug: the logger stores only the first of several ways to satisfy the goal. Options were rebuilt from BDDL and checked against the evaluator on every episode; the bad scoring was discarded unread. Image-free controls added (visibility only, 2D box geometry). **Results frozen.** |
| 10 Dec | One pipeline (`final/run_final.sh`) regenerates every number, table and figure from frozen inputs. All stages are done (detector job 15829357), and all 16 self-checks pass. |

## 3. Key design decisions and why

| Decision | Why |
|---|---|
| Rank attempts instead of thresholding "done / not done" | Phase 1 showed good ranking but poor threshold transfer. Best-of-K only needs ranking within a scene. |
| Use the evaluator's own q as ground truth | It is the benchmark's metric, so there is no hand-made success definition. |
| Frozen SigLIP + MLP rather than fine-tuning | Cheap; one model serves all tasks; easier to keep rollouts out of training. Fine-tuning helped OPEN in Phase 1 but was not carried over. |
| so400m primary, base secondary, fixed before results | Avoids picking the encoder by outcome. |
| Thresholds from out-of-task predictions on demonstrations only | Rollout data never touch training or thresholds. |
| Oracle localization first, then a detector | Separates "can it read the predicate?" from "can it find the object?". |
| Image-free controls on the same frames | Tests whether the classifier adds anything beyond pose information. |
| Report the pre-registered rule next to the proposed one | The proposed rule was chosen after seeing data. |
| Bootstrap over scenes, paired | Attempts within a scene are not independent; the scene is the unit. |

## 4. What worked and what did not (short)

**Worked**
- On all five `inside` tasks the classifier selects better attempts (oracle crops), and every 95% interval excludes 0.
- The gain grows with K (lunch box and trash, K = 2 → 4).
- The base encoder gives similar gains, so the result does not hinge on one encoder.
- The classifier is not just detecting visibility: visibility alone is much weaker.

**Did not work, or qualifies the claim**
- **2D box geometry** from simulator poses, with no image at all, matches or beats the classifier. With poses,
  geometry nearly solves `inside` ranking; the classifier's value is reading it from pixels.
- **Radio (`toggled_on`):** every attempt gets the same estimate, so the gain is 0. The on/off state is not visible
  in the crops.
- **Pre-registered frame rule:** gains shrink everywhere; sorting and collecting are no longer distinguishable from 0.
- **No held-out-task result:** the only reserved tasks the policy was trained on (books, dishes) score q = 0 on every
  attempt, so all arms tie.
- **Detector crops (OWLv2), pre-chosen τ = 0.01:** the gain shrinks to +0.02 to +0.06 and no interval excludes 0.
  - Atom accuracy falls to 0.47–0.75.
  - A stricter τ = 0.3, chosen afterwards, restores part of the gain on 4 tasks. On lunch box and collecting a
    classifier-free detector control does as well.
  - Trash stays at 0, because identical cans share one crop.

## 5. Problems met along the way (good material for the "what did not work" discussion)

- **Partial goal logging:** the rollout logger stores only the first ground option of a goal. Tasks with several ways
  to succeed (sorting: 27; collecting: 2) were first scored wrongly.
  - Caught by a reconstruction check.
  - Options rebuilt from BDDL; the bad outputs were renamed, not overwritten.
- **Viewpoint at the end of an episode:** the robot rarely looks at the container when it stops.
  - Lunch-box atoms are visible in the last 10 frames only 18% of the time.
  - Success ends an episode on the step it happens, so for radio and the last trash can only the final frame shows it.
- **Identical instances:** three identical cans get one shared detector crop, so the detector cannot count them.
- **Simulator asset drift:** recording-era 3D models are missing, so labels were built on newer assets and every
  fallback was logged.
- **Cluster issues (KOA):**
  - Isaac Sim needs specific GPU types (`quadro`/`ada`).
  - Some nodes failed to render.
  - A Vulkan crash killed one replay.
  - LOTO jobs ran out of memory.
  - fp16 overflow occurred in one fine-tuning setting.
  - A shared group allocation could not be used for this project, and long queue waits meant many jobs ran on CPU or
    short sandbox partitions.

## 6. Compute (for an appendix like the Whisper-ATC sample)

- **Cluster:** University of Hawaiʻi KOA (Slurm).
  - Accounts used: `uh` (shared CPU / GPU / sandbox partitions) and `ece605` (one job at a time; a node with 10×
    RTX A4000).
  - Rollouts need OmniGibson / Isaac Sim on `quadro` or `ada` GPUs.
- **Rollouts:** each episode is one OmniGibson run with π0.5 served alongside. Long tasks take hours per episode;
  toys was about 2.4 h.
- **Scoring:** SigLIP feature extraction on GPU, then CPU scoring and bootstrap.
- **Final pipeline:** `final/run_final.sh` with STAGE = oracle | det | analysis. Code is copied into `final/code/`
  with SHA256 sums.
- **Logging:** every submission is logged in `bestofk/SUBMISSIONS.log`. That file is the place to look for exact job
  counts and GPU-hours if the appendix needs them (not tallied yet).

## 7. Where things live

| What | Path (KOA, under `verifier_v2/`) |
|---|---|
| Frozen Best-of-K results, tables, figures, macros | `bestofk/final/{results,paper}/` |
| Final pipeline code + checksums | `bestofk/final/{run_final.sh,final_report.py,code/}` |
| Self-checks | `bestofk/final/results/CHECKS.md` |
| Design and decision log | `bestofk/DESIGN.md`, `bestofk/ONE_PAGER.md`, `bestofk/SUBMISSIONS.log` |
| Earlier full conference-style draft | `bestofk/final/paper/main.tex` |
| Phase 1 draft report | `report/REPORT_DRAFT.md`, `report/RESULTS_INDEX.md`, `report/PAPER_METHODOLOGY_AUDIT.md` |
| Phase 1 session log | `RESUME.md` |
