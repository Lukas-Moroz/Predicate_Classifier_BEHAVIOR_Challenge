# RESUME — where verifier_v2 stood when the session ended (2026-11-30 ~05:20 HST)

Read `../RESEARCH_ANCHOR_V2.md` (scope) and `README.md` (folders + data schema) first.

| Part | State | Next step |
|---|---|---|
| `encoder/` | DONE, verified offline: google/siglip-base-patch16-384 @ 41aec1c8…, `env.sh` | none |
| `data/` | DONE: 94,753 rows, 6 tasks, held-out task 0011 (top_cabinet_lkxmne), no leakage (checked by lead) | none (see DATA_REPORT.md) |
| `model/` | Code written (`extract_features.py`, `train.py`, `evaluate.py`, `smoke.py`, `run_pipeline.sh`, `train.sbatch` with extract/train/all modes, resumable features, code snapshot per run). CPU stage A (dev data) passed smoke + extract + train. **Possibly unfinished:** `cpu_verify.sh` stages B–D on real `data/samples.parquet`, final `SUBMIT.md`, eval slices (target-only, held-out same-model lkxmne_0/1/2, crop_clipped), training filter (`label != -1`, drop `near_occluder`). | Check `model/CPU_VERIFY.log` for `CPU_VERIFY_OK`. If missing, re-run `bash model/cpu_verify.sh` (CPU, ~30–60 min) and check that `evaluate.py` has the slices above. |
| `chain/` | DONE: 3-round chain with `claude -p` review. Syntax + state logic tested; reviewer dry run on a CPU run worked (2.8 min, ~$1.25, correct verdict, tool limits held). | Submit after `model/` is verified: `cd chain && bash submit_chain.sh` from a KOA login shell. |
| `data_relational/` | Handed to ChatGPT/Codex (`HANDOFF_RELATIONAL_LABELS.md`): `inside`/`ontop` labels. | Check `data_relational/FEASIBILITY.md`. |

**Headless option (no live session needed):** from a KOA login shell,
`cd verifier_v2/headless && sbatch finish_cpu.sbatch` (or `sbatch --export=ALL,AUTO_SUBMIT_CHAIN=1 finish_cpu.sbatch`
to also queue the GPU chain if the finisher declares READY). Result: `headless/runs/<job>/FINISH_REPORT.md`.

**UPDATE 05:45: model/ is DONE.** `CPU_VERIFY.log` ends with `CPU_VERIFY_OK` (lead checked). `finish_cpu.sbatch` is no
longer needed. Submit the GPU chain directly: `cd chain && bash submit_chain.sh`. One transient
`Illegal instruction` crash happened on the dev node and passed on re-run; if it appears on GPU, resubmit.

**AUDIT 2026-12-01 06:20 UTC (new session):** DONE on disk: spatial features base+so400m (3 datasets each), OPEN v2
390k features (`868c803f10b2c2c1`), detector-crop features (3 dirs `32bd5e41…`, `40cd097b…`, `77044bf2…`, not yet
mapped to datasets: check their manifests), rollout features `rollout_eval/features/54bc17a9ead7590a_vis` (11,325
rows), all 12 replays of tasks 70/85, rollouts radio ×14, trash ×6, task25 ×1. NOT started: all three LOTO jobs
(15700881 base spatial, 15698387 so400m spatial, 15698970 open_v2) are stuck pending on `shared`; ontop_v2 not built
(builder `data_relational/build_relational_v2.py` exists; the truth-label rule is NOT yet applied; Tab B's
auto-builder died with its session). Rollout scoring (exploratory, `rollout_eval/scores/oracle_v1_v3joint_real/`):
radio: v3_joint head says "on" for ~100% of frames (toggled_on threshold −11.8 is degenerate; only 5 positive
frames exist); trash inside FPR 2–11% (0 positives); task25 open(fridge) FPR 22.6%. Nothing is visually verified.

**DECISIONS 2026-12-01 (user):**
- Labels = simulator truth for that instance at the aligned frame; `-1` ONLY if the simulator value is unknown.
  Visibility / near-threshold / offset / conflicting-referent / flicker are FLAGS. Truth sets built:
  `train_sets/open_v2_truth/`, `train_sets/inside_v2_truth/` (zero -1; `train_sets/make_truth_sets.py`). Running
  LOTO jobs keep their original (pre-truth) definitions. Tab B was told to apply the same rule to `ontop`.
- Training filter is separate from labels. Default for the main results: image training excludes `not_visible`
  (INSIDE) and `near_occluder`; EVERY evaluation, incl. tracker, uses all frames. Train-on-everything = pre-registered ablation.
- Approach D (agreed): visibility as another question in the same shared model ("…is visible inside the X"), label
  from the not_visible/occluder flags; compare against baseline B (confidence-threshold tracker) in the tracker eval.
- Auxiliary questions to add (write the full list in a protocol BEFORE running): visibility; degree thresholds from
  `open_frac` (25/50/75%) and `cavity_margin_m`; occluded-by-something (near_occluder); object-in-crop (crop flags);
  both phrasings/paraphrases; contact (touching). NOT: phase-like or time-based questions. Report per question; the
  headline stays the original question; share image features across question rows (key features by crop).

**QUEUE SNAPSHOT 2026-12-01 (everything chained; nothing waits on a human):** spatial extraction base DONE
(`model/experiments/spatial/features/`), so400m jobs 15697134-36; base LOTO 15698386 and so400m LOTO 15698387
(`model/experiments/spatial_loto/loto_cpu.sbatch`, afterok chains); detector crops 15697329-31 (`grounding/detector_sets/`);
OPEN v2 390k extraction 15697612 → `model/features/868c803f10b2c2c1/` → open_v2 LOTO 15698970
(`model/experiments/open_v2_loto/`); replays: task-67 ep 0050 = array task 15692735_3, tasks 70+85 array 15698867;
rollouts: trash sel1, radio sel1/sel2 done, more queued (15698439). Agents/tabs: rollout_eval/ (crops + scorer for
rollout footage), Tab B (generalize `data_relational/build_relational.py`).
Order after jobs finish: (1) spatial_loto `compare.py` output, (2) open_v2 LOTO `select`, (3) `final_m2.sh select`,
(4) ONE held-out eval `final_m2.sh final --i-confirm-m2` only after review, (5) detector-crop extraction + LOTO to
measure the grounding drop, (6) rollout_eval extraction + scoring, (7) ontop labels from the task 70/85 replays.

**STATE 2026-12-01:** v3_joint LOTO is done (`model/experiments/v3_joint/RESULTS.md`). No predicate is visually
verified (OPEN .713 vs elapsed time .606, but only 3/5 folds; INSIDE .687 vs .724; TOGGLED .661 vs .768). The
tracker holds INSIDE through occlusion (69% on hidden frames). M1 was merged into M2 (`PROTOCOL_V3.md` addendum):
held-out tasks are evaluated once, after spatial selection, and the v3_joint candidate needs a 3-thread refit.
Running: spatial GPU jobs 15697131–36, replay 15692735_3, OPEN scale-up merge (Tab A), and the rollout task search
agent. Done: OPEN scale-up array (44/44), replays of 7 task-67 episodes (+1 running), rollout pilot on task 25
(pipeline works, π0.5 did nothing → false-positive test data).

**STATE 2026-11-30 ~21:10 UTC: deadlines ignored; maximize throughput.** Rules: `model/experiments/PROTOCOL_V3.md`
(LOTO is the primary transfer metric; the held-out task is evaluated only at milestones; "visually verified" =
LOTO balanced accuracy beats elapsed time by ≥ 0.05 in ≥ 4/5 folds).
v2 OPEN result: held-out target .655 = elapsed time .654, so not visually verified yet.
Workstreams (each owns one folder):
`model/experiments/v3_joint/` (agent: OPEN+INSIDE+TOGGLED LOTO + tracker), `model/experiments/spatial/` (agent: patch-grid
features, so400m; prepares GPU jobs), `grounding/` (agent: open-vocab detector crops; prepares GPU job),
`rollout/` (agent: shadow-mode π0.5 logging; prepares GPU job), `data_open_v2/` (Tab A: OPEN scale-up, per
`HANDOFF_OPEN_SCALEUP.md`), `data_relational/` (Tab B until Codex returns), `data_state/` (toggled_on: done).
TOGGLED features are DONE (job 15691831 → `model/features/6ef453ca33781003/`).

**STATE 2026-11-30 ~20:30 UTC (Mon). Push to Wed, slides Thu.**
- `model/experiments/v2_loto/`: an agent is running the pre-registered OPEN leave-one-task-out retraining
  (`PROTOCOL.md`, fixed before results). Results land in `RESULTS.md` there.
- INSIDE v1 features: DONE (job 15691172 → `model/features/4c5b40e8eda69624/`).
- INSIDE v2: verified by the lead (7 tasks, 56,765 rows, 3,958 train positives, no leakage, 16 shared episodes with
  OPEN have identical splits). Snapshot in `train_sets/inside_v2/`. Feature extraction job **15691820**.
- Replay continuation (ontop/nextto/touching/under, task 67 ep 1 from row 3800): job **15691821**.
- Codex is out of usage until Dec 1 14:23. Claude tabs (Sonnet 5.5): Tab A owns `data_state/` (toggled_on, per
  `HANDOFF_STATE_PREDICATES.md`). Tab B temporarily owns `data_relational/` (notes in `data_relational/CLAUDE_NOTES.md`).
- Next for the training tab: once v2 LOTO is done and the 15691820 features exist, train OPEN+INSIDE jointly with
  the same LOTO protocol (multi-source loto.py), then the memory/tracker evaluation on INSIDE `not_visible` frames.

**OVERNIGHT OUTCOME (checked next session):**
- OPEN round 1 (15683654) trained + evaluated fine. MLP balanced accuracy: val .959, familiar-task test .975,
  **held-out task .505** (AUROC .670). Zero-shot SigLIP .652 on held-out. The review step failed:
  `~/.local/bin/claude` is an absolute link into `/root/...`, which is broken on compute nodes. FIXED in
  `chain/review.sh` and `headless/finish_cpu.sbatch` (resolve link, else newest `~/.local/share/claude/versions/*`;
  tested). Rounds 2–4 skipped correctly.
- Codex INSIDE (15683669): its bubblewrap sandbox failed under Slurm, so no work was done. Running it unsandboxed is the
  user's decision.
- ONTOP replay (15683679): worked about 55 min (raw rows 0–3800 of 7196; `ontop(plate_232, sink)` true with
  touching) then an Isaac Sim Vulkan GPU crash. The Slurm restart died on `mkdir` (run dir exists). Partial results:
  `data_relational/replay-15683679/results/relations.incomplete.jsonl`.

**SUBMITTED 2026-11-30 ~06:00 HST:** OPEN chain rounds 1–4 = jobs 15683654 → 15683655 → 15683656 → 15683657
(MAX_ROUNDS=4); Codex INSIDE labels = 15683669 (`shared`); ONTOP replay pilot = 15683679 (with the EULA fix; the
earlier 15683670 without the fix was cancelled). Check: `chain/STATUS.md`, `chain/logs/`, `model/runs/chain_r*/review/`,
`headless/logs/codex-15683669.log`, `data_relational/OVERNIGHT_REPORT.md`, `data_relational/replay-15683679/`.

**(Done) Before submitting `data_relational/replay_relations.sbatch` (Codex's GPU job), add to it:** `unset APPTAINER_BIND
SINGULARITY_BIND` near the top, and to its `apptainer exec` line `--writable-tmpfs --env OMNI_KIT_ACCEPT_EULA=YES`. That
is how the team's working OmniGibson GPU launch is set up (`og/HANDOFF.md` line 24). Without it, Isaac Sim may stall on
the EULA or `--nv` may fail. `chain.sbatch` already unsets those variables.

**Yesterday's GPU failure (job 15668818) is guarded against:** it was `adaptive_avg_pool2d_backward_cuda` having no
deterministic CUDA implementation under strict determinism (CNN backward). The new pipeline has no backward through
the encoder (frozen, no_grad), and `run_pipeline.sh` now retries a smoke test once with `DETERMINISM=warn` if strict
mode hits that kind of error (recorded in `DETERMINISM_FALLBACK.txt`; tested with a stub for 3 cases). Recommended
submit: `MAX_ROUNDS=4 bash submit_chain.sh`. Note: this fallback and the `hard_near_threshold` eval slice were added
after `CPU_VERIFY_OK`; both were unit-tested, not re-run end to end.

**Hard examples (user decision 05:50):** borderline −1 rows now get their simulator label.
`train_sets/make_open_hard.py` → `train_sets/open_hard/` (591 rows: 379 open, 212 closed; rule `open_frac > 0.05`
reproduces every existing label exactly). The chain trains on this by default. `evaluate.py` has a new slice,
`hard_near_threshold` (tested). `not_visible` rows (inside, object in a closed container) stay out of image training
and are used to evaluate the memory/tracker layer.

**Overnight plan (2026-11-30):** (1) `cd chain && bash submit_chain.sh` → OPEN trained + reviewed by morning; (2) close interactive Codex, then `sbatch headless/codex_label.sbatch` → INSIDE labels in
`data_relational/` (Codex proved offline INSIDE works for task 67: `data_relational/FEASIBILITY.md`).
**Next day:** merge `data/samples.parquet` + `data_relational/samples.parquet` (same schema), then run the chain with
`CHAIN_SAMPLES=<merged>` to train ONE model on open + inside.

Untested until the GPU runs: CUDA path end to end, Claude API reachability from GPU nodes.
Deadlines: presentation Thu 2026-12-03 morning (`../presentation/SLIDES_OUTLINE.md`); papers ~2026-12-10.
Tip: start the next Open OnDemand session on a longer partition than `sandbox` (it ended after 4 h).

## LATCH MISFIRE DIAGNOSIS 2026-12-01 (rollout_eval, scores/oracle_v1_v3joint_real_thrv2; EXPLORATORY, n tiny)
Question: why do latch false completions occur (trash 2/3 atoms, fridge 1/1, radio 2/2 all-negative eps)? Answer: mostly NOT the latch; the per-frame head is wrong/uncertain in persistent runs.
VERIFIED (per_frame.parquet, steps.jsonl, contact sheets rollout_eval/crops_qc/latch_*.jpg, fridge_full.jpg):
- Latch 3:0.5 = 3 consecutive frames (stride 3 steps => ~9 sim steps) with margin 0.5 logit. False runs last up to 8-10 frames, so k=3 cannot reject them; logit noise ~+-1 around threshold.
- Trash inside (ep 309, cans 2/3): logit hovers -1..+1 around thr -0.06 for hundreds of frames while truth=0. Crops (crops_qc/latch_trash309_can2.jpg) show wrist view looking into bin with the gripper over the opening, can not visibly inside => hard negative from this viewpoint (truth looks right). Can-3 sheet rendered, not yet viewed.
- Fridge open (ep clearing_food_301_0): fridge joints stay ~0 whole episode (max 0.013 rad of 2.356 range, 0.6% < 5% rule) => label 0 is CORRECT. The large open dark door visible in the crop (166-720 wide box) is a different object (oven/dishwasher/cabinet door). Head answers "an open door is visible", not "this fridge is open": REFERENT/CROP problem (same family as detector instance confusion, even with sim crops).
- Radio toggled_on: logits sit -4..-6 vs thr -6.2 (tail), several crops clipped at image edge; head AUROC 0.565 on 5 positives. Calibration/ranking, not latch.
INTERPRETATION (not verified): fixing the latch alone only delays false alarms. Candidates: (1) sustained-window latch (>=80% frames above thr over ~1 s, larger margin) with settings chosen on LOTO tracker frame_predictions (v3_joint/tracker), rollouts only as check; (2) tighter object-only crops; (3) visibility / object-in-crop questions (window B) so the head can say "not visible"; (4) hard negatives "can held above bin".
Open item: view can-3 sheet; do not tune latch on these rollouts.
- UPDATE (can-3 sheet viewed): crops_qc/latch_trash309_can3.jpg, steps 4332-4386: gripper holds the can (blue top) at the bin rim, above/beside the opening, never dropped; truth 0 correct. Both trash false alarms = hard negative "held at/above opening" (viewing-angle ambiguity), not label/crop errors. Only the fridge case is a referent/crop problem. Open item closed.

## D: DETECTOR-CROP LOTO 2026-12-01 (grounding/loto_detector/: DESIGN.md, RESULTS.md, results.json, results_tables.md; EXPLORATORY, 1 seed, 3-6 folds)
Same folds/config as v3_joint (A_mlp256_do0.5_wd0.01_ep20), OWLv2 detector crops (detector_sets/owlv2_cfd3195b) replacing oracle crops; held-out NOT evaluated; loto_v3.py unedited; no jobs submitted by agent.
Feature dirs: 40cd097b=open_hard, 32bd5e41=inside_v2, 77044bf2=toggled_v1. Fairness check: oracle refit of fold 62 reproduced v3_joint logits exactly (max diff 0.0).
| predicate (folds) | BA oracle->detector | AUROC oracle->detector | folds worse |
| OPEN (5) | 0.713 -> 0.658 | 0.820 -> 0.701 | 2/5 |
| INSIDE (6) | 0.687 -> 0.688 | 0.672 -> 0.732 | 2/6 |
| TOGGLED_ON (3) | 0.661 -> 0.591 | 0.807 -> 0.720 | 2/3 |
- OPEN lead over elapsed-time baseline shrinks +0.108 -> +0.052; tasks 2 and 8 break (0.816->0.512, 0.604->0.492). TOGGLED_ON task 70 collapses (0.692->0.489; only 3 folds).
- no_detection slice: only INSIDE usable (141 rows, 11 pos): acc 0.81 -> 0.50. TOGGLED_ON 1 row, OPEN 0 rows (OWLv2 min score 0.01 always returns a box).
- Instance confusion (PROXY defined pre-run: detected box centre outside oracle crop; oracle box is padded/loose for small objects): OPEN BA 0.62 -> 0.48, AUROC 0.72 -> 0.30 (below chance => wrong cabinet).
- No predicate's "visually verified" status changes. INSIDE AUROC gain is within noise.
Takeaway (interpretation): grounding/crop isolation is the bottleneck, consistent with the fridge referent finding (see LATCH MISFIRE DIAGNOSIS). Supports window B visibility/object-in-crop questions.
Note: agent killed a duplicate job by mistake (one fold, rerun); transient "Illegal instruction" crashes rerun. No effect on results.

## C: ONTOP_V2 BUILT 2026-12-01 (data_relational/ontop_v2/, DATA_REPORT.md)
117,032 rows, zero -1 labels (truth rule). 20 episodes: task 67 x8, 70 x8, 85 x4 (85 = test_heldout_task; shared-episode splits consistent). Offset f-2 confirmed (ROW_OFFSET=-2 from build_inside.py; "f+2" was a typo). Task-67 regression vs ontop_v1: 100% agreement (25,315/25,315 where v1 != -1); ontop counts -1/0/1 653/5138/1425 -> 0/5289/1927. under: no positives.
VERIFIED (lead viewed ontop_v2/crop_sheet.png): task-70 chicken_breast/plate tiles ep14003 f28613, ep14006 f56838, ep14007 f62515, ep14005 f48665 show chicken clearly on held plate, labelled 0; visually identical neighbours labelled 1. => simulator ontop(chicken, plate) flickers while plate is carried (contact chatter). Positives 9,578 vs negatives 6,328 on that pair.
DECISION (proposed, consistent with truth rule): keep labels as simulated; EXCLUDE task-70 chicken/plate rows from training + headline via filter (flag needs_visual_check on all 70,488 task-70 rows); report separately as "simulator truth unstable for ontop with carried support".
Other: "the plate" with two plates flagged conflicting_referent (task 67: 544, task 85: 1,459 rows), not resolved. Task 85 plate_133 has only 1 positive. ontop_v2_truth_regress67.log overwritten by rerun error (data untouched; numbers in *_compare.log).

## D follow-up: THRESHOLD TRANSFER 2026-12-01 (grounding/loto_detector/RESULTS.md corrected, sheets/)
With detector crops the pooled OPEN threshold moves -5.6 -> +2.2; tasks 2/8 open targets score median -3.2/-4.0 => ~all called closed (4% / 0% open targets right) even when the detector found the right cabinet. Ranking survives (target-row AUROC task 2 0.73 vs oracle 0.86; task 8 0.61 vs oracle 0.54). Detector also picks dishwasher (task 8) / TV/fireplace (task 2) sometimes. Using the oracle threshold makes OPEN worse overall (0.591).
SYNTHESIS (interpretation): calibration, not ranking, is the common failure across (a) detector crops, (b) rollout radio, (c) old degenerate toggled_on threshold. Logit offsets shift by task/scene/crop type; one global threshold does not transfer.
CANDIDATE FIX (not yet pre-registered): per-episode relative calibration: score relative to the same object's score in the first frames of the episode (initial state usually known, e.g. closed), no privileged state at runtime. CPU-only on existing OOF logits. Needs its own protocol + LOTO selection before running.

## CALIBRATION 2026-12-01 (model/experiments/calibration/: PROTOCOL.md pre-registered, RESULTS.md; CPU on existing OOF logits; EXPLORATORY)
LOTO mean-fold BA, threshold chosen on OTHER tasks (stricter than v3_joint's pooled-OOF threshold, which included the test task => v3_joint published BA is optimistic: oracle open 0.713 vs 0.646 here, toggled_on 0.661 vs 0.545).
Winner: subtract median logit of first K frames of the episode (runtime-legal). Passes pre-registered rule (>=+0.02, majority folds): oracle open (0.646->0.689, 3/5), oracle toggled_on (0.545->0.739, 3/3), detector toggled_on (0.477->0.682, 3/3). Detector open +0.071 but 2/5 folds (fails). inside no gain. toggled_on still < elapsed-time 0.768. Task 2 fixed (0.52->0.76 oracle), task 8 stays ~0.5. Start-state false in first frames: open/toggled 100%, inside 94%.
Rollouts (frozen): radio FPR 63%->3.4% but TP 4/5->0/5; trash inside FPR 3.2%->68%; fridge open 16%->68%. Cause (interpretation): rollout episodes start with object far/out of view (fridge start median -13.4) => reference too low. Needs a variant whose reference uses frames where the object is clearly in view (new pre-registration). Calibration transfers to demos, NOT to policy rollouts as built.
IMPORTANT for reporting: quote LOTO numbers with thresholds chosen excluding the test task.

## ONTOP LOTO PREPARED 2026-12-01 (model/experiments/ontop_loto/: DESIGN.md pre-registered; submit with verifier_v2/submit_ontop.sh)
Features -> model/features/c52c3500f3df8d92/ (~35 min GPU). Pool tasks 67,70 only => 2-fold LOTO (weak; any "verified" = "passes rule on 2 folds (weak)" until M2). under dropped (203 pos). Arm R: ontop_v2 alone, full v3 grid. Arm J: ontop added to v3 joint head (winner config), checks open/inside/toggled per fold vs v3_joint.
Chicken/plate filter could not be applied to training (flag on all task-70 rows => fold 67 has no train data); instead fold 67 = clean-truth test, fold 70 = unstable-truth test, stable-truth slice (no flicker/offset_ambiguous) reported; conflicting_referent excluded from train+score. Smoke on random features passed the verified rule => 2-fold rule is weak. If J OOMs: resubmit WORKERS=2.

## HELD STATE BUILT 2026-12-01 (data_relational/held_replay/held_state.parquet; CPU, no replay needed)
Held object ids decoded from the grasp payload in the raw demo rows (FEASIBILITY.md parser had skipped it). One row per inside_v2_truth sample (56,765), aligned f-2; cols held_left/right, item_held, container_held, any_held, robot_in_row. Task 85 rows included (filter as usual). Visual check held_sheet.png (pool only) consistent. Unresolved: 2 runtime-created objects in task 62 (egg halves), irrelevant.
"Held at/above opening" candidates (label 0, item held, cavity margin -5..0 cm): 833 rows (train 494, val 78, test_episode 86, held-out 175). item_held true 18,118 rows (1,993 label 1). => window B can now build the held-at-opening question (protocol rule already written, 5 cm margin).

## ROLLOUT SCORING CHAIN 2026-12-01 (rollout_eval/submit_after_rollouts.sh, table_cpu.sbatch, score_cpu.sbatch, report_v3.py)
Chain: table (afterany rollouts) -> oracle extract + detector->detector extract (GPU) -> score (thr v2) -> SCORES_V3_<NAME>.md. Dry run: 14 episodes, 1,040 rows, 84 labels vs steps.jsonl 0 mismatches. Submitted as NAME=oracle_v2 after shadow jobs 15705585-87, 15706404-05, 15706410-13.
First real inside positives in trash sel2/sel3 (eps 306, 310): dry 150-row subset AUROC 0.88 on 13 pos frames but TPR 0 at threshold (calibration). Tiny/exploratory.
Detector scoring of oracle_v1 rollouts (scores/detector_v1_v3joint_real_thrv2, SCORES_V3_oracle_v1.md): radio FPR 0.632 -> 0.136, AUROC 0.565 -> 0.760 (5 pos; hypothesis: oracle radio boxes clipped/loose, unchecked); trash 0.032 -> 0.019; fridge 0.159 -> 0.179.
Caveats: detector score job hangs PD if detector job fails (cancel by hand). Only 1 of 4 finished trash episodes appeared in old oracle_v1 scores (not investigated; new table rebuilds all).

## QUEUE NOTE 2026-12-01 ~07:50 UTC
open_v2 LOTO OOM-killed twice (15705515; 15706117 at 64G/4 workers). DESIGN's 7.2 GB/worker underestimates (fit-time inputs + main process copy): >16 GB/worker. Resubmitted advice: --cpus-per-task=9 --mem=120G --time=1-00:00:00 WORKERS=3 (~15 h est.); if OOM again WORKERS=2. Check peak with sacct -j <id> -o MaxRSS.
Finetune baselines 15706401_[0-3] done (~2 min/fold); cache 15706400 running -> smoke 15706402 -> train 15706403_[0-7].
Questions: 15706069 (A0 A1) -> 15706486 afterany (A0 A1 A3, held-at-rim Q6).
Rollout chain (NAME=oracle_v2): table 15706473 -> extract 15706474 / detect 15706475 -> det-extract 15706476 -> score 15706477/78, after shadow 15705585-87, 15706404-05, 15706410-13.
ontop: extract 15706440 (running) -> LOTO 15706441.

## OVERNIGHT AUDIT 2026-12-01 ~19:40 UTC -> audit_20261201/SUMMARY_AND_PLAN.md
open_v2 LOTO failed (OOM, 0 folds). Questions arm A0 gives OPEN 0.873 vs elapsed 0.572 on 24 LOTO folds (23/24 ahead by >=0.05, thr excl. test) = first predicate passing the rule.
Caveat: 3 scenes, all test-task object models also in train. Held-out 82/83/86 = new scene Rs_int + mostly new models => M2 held-out eval is the real test (user decision pending).
Finetune +0.038 over frozen (6/8 runs). Spatial/ontop fail with thr excl. test. Rollout detector stage timed out (resumable).

## OVERNIGHT RESULTS 2026-12-01 (read 19:50 UTC) - part 1: questions + ontop
QUESTIONS (model/experiments/questions/, selection.md, compare_A1_A0.md, compare_A3_A0.md, tracker/). Pool = truth sets (open_v2_truth, inside_v2_truth, toggled_v1) => numbers NOT comparable to v3_joint; thresholds pooled-OOF (includes test task => optimistic).
- A0 (original only) macro 0.772 (inside .708, open .875, toggled .733); A1 (+visibility) 0.784 (+0.012; inside +0.027 5/6 folds, open +0.002, toggled +0.006); A3 (+held-at-rim Q6) 0.758 (-0.014).
- Visibility-as-question (D) vs confidence tracker (B): D-B = -0.012, D ahead 1/6 -> pre-registered verdict: no evidence visibility question helps tracking. Q1 "is visible" itself predicted near chance (fold bacc .50-.59).
- Held-at-rim (A3) did NOT reduce near-rim inside false alarms: rim FPR A0 .551 -> A3 .587 (selected config; 0-2/5 folds lower across configs). A1 made rim FPR worse (.788). Near-rim slice = 361/363 held rows.
ONTOP (model/experiments/ontop_loto/, R/selection.md, J/). 2 folds (67, 70) => weak.
- R selected A_linear_wd0.01_ep5: nextto .649/.701, ontop .570/.631, touching .554/.619 (bacc/AUROC); vs elapsed .561/.500/.491. ontop/touching "pass rule on 2 folds (weak)"; nextto 1/2. Absolute level low (~0.55-0.65).
- J (ontop added to v3 joint head): inside .687->.703 (AUROC .672->.757), open .713->.703, toggled_on .661->.584 (task 70 -0.206: the ontop task shares task 70 => interference).
OTHER: spatial LOTO fits done but compare.py crashed (TypeError line 79) -> fork fixing. Finetune: smoke OK 83.8 img/s; 6/8 runs done, lr3e-5 two folds failed non-finite grads -> fork reporting. Rollouts: table 57 eps/296k rows, oracle scores SCORES_V3_oracle_v2.md done; detector job hit 4h limit at chunk 166/224; 5 shadow jobs died 09:07 "cannot render RGB" (gn-16-26-00, gn-16-30-00, gn-16-18-00) -> fork preparing submit_redo.sh. open_v2 LOTO never resubmitted after 2nd OOM.

## OVERNIGHT RESULTS part 2: SPATIAL LOTO (model/experiments/spatial_loto/compare/compare.md; final_m2/m2_selection.json)
Fits complete 550/550 per encoder. compare.py bug fixed (el0[p] is a dict -> ["mean_fold_bacc"]; sanity warning only; .bak kept). Base G_* reproduces v3_joint A_* within 0.0018.
M2 selection (final_m2.sh select, no held-out read): so400m GC_mlp64_do0.5_wd0.01_ep20 (pooled + scalars), macro bacc .727 / AUROC .839 (7-way tie on primary, AUROC tiebreak).
bacc/AUROC, gap vs elapsed, folds ahead: open v3 .713/.820 -> base S4 .711/.855 (4/5 YES) -> so400m .745/.886 (+0.139, 4/5, VISUALLY VERIFIED by pre-registered rule); inside .700/.774 (-0.024, no); toggled_on .736/.856 (-0.032, no).
CAVEAT: bacc uses pooled-OOF threshold (test task included => optimistic). AUROC (threshold-free) improves for all 3 predicates with so400m. Before M2 final: recompute open verdict with thresholds chosen excluding the test task (stricter rule) - not yet done.
final NOT run (needs user review + --i-confirm-m2).

## OVERNIGHT RESULTS part 3: FINETUNE (model/experiments/finetune/results/main/RESULTS.md)
open_v2 every-4th-frame subset (62,037 rows, 24 tasks, 4 task-grouped folds; easy set: elapsed .565). Selected last4 lr1e-5 epoch 1: bacc .909 / AUROC .966 vs b2 frozen v3 winner .871/.933 (+0.038, CI [.025,.052], 4/4 folds, 22/24 tasks: PASSES pre-registered rule) vs b1 .853/.924. Epoch-0 control .8528 vs b1 .8530 (passes). Pooled-OOF threshold (optimistic) caveat applies.
lr3e-5 folds 0,2 (array 4,6) never trained: in-job 6-step guard without warmup trips on fp16 overflow. Agent added SMOKE_STEPS env to train_gpu.sbatch (default 6; .before_smoke_steps kept) - a guard change, report it. Rerun: cd finetune && sbatch --array=4,6 --export=ALL,SMOKE_STEPS=30 train_gpu.sbatch ; then bash pyrun.sh ft.py report --out results/main_v2.

## OVERNIGHT RESULTS part 4: ROLLOUTS (rollout_eval/SCORES_V3_oracle_v2.md, calib_check_oracle_v2.md)
57 eps, 127,883 visible frames, oracle crops, thr v2 (v3_joint head). Policy success: radio 5/14, trash 1/20, fridge 0/1.
- trash inside: 11,066 pos frames, 15 atoms, 9 eps. AUROC .704, FPR 2.4%, TPR 11.2% (conservative threshold). Per run AUROC .47 (sel1) - .90 (sel2).
- radio toggled_on: 7 pos frames / 5 eps, AUROC .512, FPR 66% (chance).
- fridge open: FPR 15.9%, no positives.
- latch false completions 54/134 atom-episodes.
- frozen per-episode calibration on rollouts: trash FPR 2.4->26.4%, TP 1,241->4,116, AUROC .704->.624; radio FPR 66->14%, TP 5->0; fridge FPR 16->68%. Does not transfer.
Render failures (gn-16-18/26/30-00) left missing: radio sel4 313,314,317-320; sel5 305-310; sel6 311-320; trash sel3 313-315; sel4 319,320. Detector 15706475 done 166/224 chunks (resumable).
Redo: scancel 15706476 15706478; bash verifier_v2/submit_redo.sh (5 rollout jobs, excluded nodes, skip done eps; detector 6h -> det extract tables/detector_v2 -> score oracle_v2 adds detector). Rescore incl. redo episodes (NAME=oracle_v3) commented out (~8-10 GPU-h).
NOTE: rollouts scored with v3_joint head; the M2-selected so400m spatial model is not yet applied to rollouts (needs so400m spatial features of rollout crops).

## STRICT-THRESHOLD RECHECK (model/experiments/strict_threshold/; sensitivity reanalysis of existing OOF, NOTE.md written first)
Threshold per fold chosen on other folds (test task excluded). so400m M2 model: open .745 -> .679 (elapsed strict .601, gap +.079, ahead 3/5, needs 4 => NOT verified; task 2 .839 -> .537; task 67 behind elapsed both ways); inside .700 -> .698 (+.013, 4/6, no); toggled_on .736 -> .552 (-.099, no). Base S4 open .711 -> .638 (3/5, no). v3_joint open .713 -> .634 (2/5).
=> Under strict thresholds NO predicate of any LOTO model is visually verified. AUROC (threshold-free) unchanged: so400m open .886, inside .774, toggled .856.
Finetune (open_v2 subset, 4 mixed-task folds): strict .905 vs b2 .869 (+.035, CI [.022,.051], 22/24 tasks), b1 .851, elapsed .559 => holds.
INTERPRETATION: ranking is good, per-task calibration is the failure (same as detector/rollout/calibration findings). Report AUROC + strict bacc; the pooled "YES" for open must not be quoted as verified.

## SO400M ROLLOUT SCORING PREPARED (rollout_eval/spatial_so400m/; submit.sh)
GC = so400m pooled img emb + query text + 2 zero-shot scalars (query, negated). Parity on training frames cos 1.0000; JPEG re-save cos .967-.979 (rollout domain gap, uncorrected). Head fit on 88,631 non-held-out pool rows; thresholds M2-pooled (open -4.95, inside .69, toggled -6.52) and v2 rule (open -3.49, inside .68, toggled -5.11). Fold-70 refit corr .9998 (CPU float drift; check relaxed). ~3.6 GPU-h for oracle_v2 (127,883 rows), job asks 8h, resumable -> CPU score -> SCORES_SO400M_oracle_v2.md (paired vs v3_joint).

## STRICT open_v2 + FINETUNE v2 (2026-12-01 ~22:00 UTC; strict_threshold/open_v2/, strict_threshold/finetune_v2/, finetune/results/main_v2/)
open_v2 LOTO (24 folds, full open_v2 set): selected C_mlp256_do0.5_wd0.01_ep20 bacc pooled .881 -> strict .879 vs elapsed strict .567 (gap +.313), ahead 23/24 (need 20) => VISUALLY VERIFIED under strict threshold too; AUROC .939. A_mlp256 (v3-winner family) .876 strict, 23/24, verified. Only task 8 behind elapsed. NOTE: open_v2 is the easy/full open set (vs open_hard where v3/spatial fail strict).
Finetune all 8 runs (results/main_v2): selection rule (ties within .005 -> AUROC -> fewer epochs) still picks last4_lr1e-5_ep1 (.909 pooled / .905 strict); lr3e-5_ep2 best raw (.912 / .910) but loses tie-break. vs b2: +.038 pooled, CI [.025,.052]; strict +.035, CI [.022,.051], 22/24 tasks, 4/4 folds => fine-tune beats frozen (pre-registered rule) holds.

## SO400M ON ROLLOUTS (rollout_eval/spatial_so400m/SCORES_SO400M_oracle_v2.md; paired 127,883 frames, oracle crops; EXPLORATORY)
trash inside AUROC base .704 -> so400m .724 (FPR .024 -> .030, TPR .112 -> .071); radio toggled_on AUROC .512 -> .668 but FPR .66 -> .92 (calls ~all "on"; 7 pos); fridge open FPR .159 -> .026 (v2 thr). Latch false completions (never-true atom-episodes) 29 -> 25 of 104. Per-run trash AUROC .66-.87.
=> Larger encoder: small ranking gain on real rollouts; thresholds still do not transfer. Not a clean size ablation (also differs in inputs/head).
Queue 2026-12-02: redo rollouts 15711146-50, detector 15711151 (+extract 15711152, score 15711153) pending on GPU Priority; not needed for Thursday.

## REPORT PACK 2026-12-02 (verifier_v2/report/: size_ablation.md, figs/, HELDOUT_READINESS.md, RESULTS_INDEX.md)
Size ablation (post-hoc, same 50 configs/folds, only encoder changed; median so400m-base): open AUROC +.054 (48/50), strict bacc +.048 (41/50); toggled AUROC +.097, bacc +.061 (43/50); inside AUROC +.044 (35/50), bacc -.001.
Figs a-e + failures/. Fix before use: fig a y-label "held-out task" -> "left-out task (LOTO)"; fig b legend "base/so400m, open_hard" should read "v3_joint datasets (open_hard/inside_v2/toggled_v1)".
HELD-OUT: M2 (so400m) ready: open task 11 (already seen twice => not clean), inside 85, toggled 89: `cd model/experiments/spatial_loto && bash final_m2.sh final --i-confirm-m2 --threads 3`. BLOCKER: open_v2 (strongest result) has no held-out path; its held-out tasks 82/83/86 (new scene) never evaluated; DESIGN said M2 should include it. Decide before any held-out number is seen.

## FINETUNE_V2 PREPARED (model/experiments/finetune_v2/; submit.sh; CPU_VERIFY_OK)
A: fine-tune on open_hard, v3_joint OPEN LOTO folds (2,8,25,67,70), all 55,755 rows, lr1e-5 recipe, epochs 1-3, baseline frozen v3_joint winner same folds, primary = strict bacc; rule ahead in 4/5. Smoke now warmup-aware, 30 steps. ~3-3.75 GPU-h + 15 min CPU cache (~25 GB).
B: refit selected finetune (last4 lr1e-5 ep1) on all 62,037 non-held-out open_v2 rows (~0.3-0.5 GPU-h). Held-out scoring heldout_gpu.sbatch requires HELDOUT_CONFIRM=yes + --i-confirm-heldout, refuses second run, threshold from finetune CV results (caveat: CV models trained on 18 tasks).

## OPEN_V2_SO400M PREPARED (model/experiments/open_v2_so400m/submit.sh; CPU_VERIFY.log)
Clean size ablation on open_v2: same feature code/configs/24 folds/selection, only encoder. GPU extract ~11.1 GPU-h (16h req, resumable) -> CPU LOTO+report (6 CPU, 120G, 36h, WORKERS=2, ~20-30h). Pre-registered reading: on C_mlp256_do0.5_wd0.01_ep20 "so400m helps" iff strict bacc +>=0.01 and better in >=16/24 folds.

## FINETUNE_V2 RESULTS 2026-12-02 (model/experiments/finetune_v2/results/main/RESULTS.md; report run on CPU by lead)
open_hard, 5 LOTO task folds (2,8,25,67,70), strict thresholds primary. Selected last4 lr1e-5 ep1: strict bacc .752 / AUROC .874 (pooled .765) vs frozen b2 .578 / .797, elapsed .601.
Rule1 vs b2: +.174, CI [.073,.288], 5/5 tasks -> beats frozen. Rule2 visually verified (vs elapsed): +.152, 4/5 tasks -> VERIFIED (CI [-.015,.279] crosses 0; 5 folds). Rule3 epoch-0 control .5757 vs b1 .5779 -> pass.
Per task strict: 2 .857, 8 .767, 25 .906, 67 .505 (fails; elapsed .685), 70 .728. ep2/ep3 collapse on task 2 (.500) => epoch-1 selection matters.
NOTE: b2 here (open_hard-only head, .578 strict) is lower than v3_joint joint-head strict open (.634); report both.
Also done: redo rollouts 15711146-50 exit 0; detector 15711151 done (tables/detector_v2); detector extract 15711152 + score 15711153 pending. Refit (all 24 tasks) DONE; held-out scoring NOT run.

## OPEN_V2 HELD-OUT PATH BUILT (model/experiments/open_v2_heldout/; PROTOCOL.md first)
Refit C_mlp256_do0.5_wd0.01_ep20 on all 248,011 pool rows; threshold pooled-OOF -1.0299 (strict median of per-fold thresholds identical); elapsed baseline thr .5374. Verdict pre-registered on tasks 82/83/86 (scene Rs_int, unseen): gap >= .05 over elapsed and ahead on all 3. Task 11 reported separately (not clean), plus test_episode. Guards: --i-confirm-heldout, STARTED lock, no second run.
Command (CPU, one time): cd model/experiments/open_v2_heldout && bash run.sh final --i-confirm-heldout --threads 3
Held-out commands pending user execution: (a) finetune_v2 heldout_gpu.sbatch HELDOUT_CONFIRM=yes; (b) spatial_loto final_m2.sh final --i-confirm-m2; (c) above.

## DECISION 2026-12-02 (user): SCOPE = ALL 100 TASKS
Goal: label all 100 BEHAVIOR tasks for every predicate obtainable from simulator state, train on all, find the best classifier on BEHAVIOR data. Thursday (Dec 3) = checkpoint of current results; report (Dec 10) = full expansion. Coverage fork (verifier_v2/coverage/) is inventorying + proposing a NEW reserved held-out set (HELDOUT_V3_PROPOSAL.md) chosen before any new labels exist; existing held-out tasks 11,82,83,85,86,89 stay reserved.
Lead recommendation: run the current held-out tests now as the Thursday checkpoint; reserve the new held-out set for the final all-task model.

## CODEX OVERNIGHT 2026-12-02

Prepared `OVERNIGHT_JOBS.sh` and `OVERNIGHT_JOBS.md`. The queue first clears the CUDA-only node exclusions on 15711152, then stages an isolated OPEN expansion across 26 development tasks and chains base and so400m features to strict LOTO. Frozen reservation and pre-registration are in `overnight/`. No jobs submitted and no held-out evaluation run. Other OPEN categories, state expansion, new relational replay jobs, and expanded fine-tuning remain open. Live Slurm execution and full-pool processing remain unverified.

Local checks reproduced the reservation, reconciled 218 inherited episode splits and validated f−2 and complete depth coverage on 3,925 task-14 rows from two cached development episodes. The launcher passed a seven-submission mock scheduler run and shell syntax checks.

## CODEX PHASE 0 · 2026-12-02

Job and artifact audit in `jobs/STATUS_2026-12-02.md`. All 26 OPEN tasks were staged. The OPEN array produced both output files for 25 tasks. Task 33 failed because its recorded cabinet model had no joint evidence in the builder. The v3 detector timed out and has a partial cache. Detector v2 scores and oracle v3 scores are complete. The repair launcher uses KOA accounting to guard retries. The pinned archive search found no matching cabinet hash. Live scheduler states and replacement jobs are unverified. No jobs submitted and no held-out evaluations run.

## CODEX PHASE 1 · 2026-12-02

Built both corrected figure PNGs in `report/figs/`, a seven-slide text outline and an exploratory rollout one-pager. The 85-episode oracle v3 result and the paired 57-episode v2 subset are shown separately. Job 15716462's available logs and OOF files were incomplete, so the size verdict is pending. The checkpoint script publishes the pre-registered fixed-config verdict once the existing report is complete. No jobs submitted and no held-out evaluations run.

## CODEX PHASE 2 · 2026-12-02

Staged proof, batch, joint frozen LOTO and one-epoch fine-tune launchers in `jobs/`. Pre-registration is in `jobs/DESIGN.md`; the runbook lists each gate and its inputs. The first queue is eight OPEN category proofs, six TOGGLED_ON proofs, two FROZEN proofs and one all-task replay inventory job. Local checks cover shell/Python syntax, the scheduler stubs, the strict verdict boundary, two cached development state episodes, and a task-80 replay CPU preflight. New batch labeling, contact replay, joint training and the warm-up smoke remain unverified. The full rollout detector score, matching task-33 cabinet asset and the OPEN v2 so400m verdict remain pending. No jobs submitted and no held-out evaluations run.

## KOA proof checkpoint · 2026-12-02 20:09 UTC

The owner submitted detector retry 15723974 → 15723975 → 15723976 and Phase 2 proofs 15723977–79. The detector cache added chunks 175–177 after restart. The replay inventory and eight unary state proofs have READY outputs. Task 66 first failed on AttachedTo. The Phase 2 wrapper now includes its one-slot serialized width so ToggledOn can be read with the existing object-boundary validation. A local cached rerun produced 1,242 samples and a contact sheet. Task 47's FROZEN proof has only negatives. OPEN recycling-bin task 61 produced a contact sheet for owner review. The other seven OPEN task/category proofs stopped at recording-asset hash checks. Their logs and proof work directories are retained.

## KOA checkpoint · 2026-12-03

OPEN v2 so400m job 15716462 finished. The fixed configuration gained .003069 strict balanced accuracy and .005222 AUROC over base, with 14/24 strict balanced accuracy wins. This falls short of both pre-registered requirements. See `report/VERDICT.md` and the paired report JSON.

Detector retry 15723974–76 published the paired v3 report on 85 episodes and 159,640 visible scored frames. Trash INSIDE AUROC .706 → .662, FPR 2.3% → 2.7%, TPR 11.3% → 7.8%. Radio had 15 positive frames. Updated the Thursday outline and rollout one-pager. These shadow-mode results are exploratory.

State batch 15724335 published all eight task/predicate outputs. FROZEN task 47 logged zero positives in 20 episodes. The first task-80 staging allocation 15725404 failed while serializing a path. The corrected wrapper reused staged media and passed a local asset and three-pair check on 8,579 state rows. The guarded retry is ready. Live replay and crops remain unverified. Task 33 still lacks its recording-matched asset. No held-out evaluations were launched.

## Paper evidence checkpoint · 2026-12-03

Drafted `report/REPORT_DRAFT.md` and `report/SUBMISSION_WORKLIST.md` with links to experiment evidence, figures, methods and limitations. The draft uses the current project scope and does not assume a venue or page limit.

Completed the exploratory endpoint, latency and stopping analysis from the existing v3 shadow scores. See `report/paper_rollout/DESIGN.md`, `provenance.txt`, and `results_v1/`. The independent rerun reproduced all outputs byte for byte. The terminal logged BDDL conjunction agreed with simulator success on 84 goal-covered episodes. Under the fixed latch, simulator and detector crops yielded 47 and 45 false first stops and zero valid first stops. The separate fridge pilot is missing two modeled existential conditions for full-goal evaluation.

Audited the completed development state batch from 15724335. Its 136,141 rows cover seven tasks and 160 task–predicate–episode entries. All labels matched the sidecar truth and f−2 alignment. These rows are newly audited coverage, independent of the published OPEN and rollout results. See `report/paper_coverage/state-batch.csv` and its audit command.

## Paper queue and methodology audit · 2026-12-03

Prepared `jobs/PHASE3_paper_rollouts.sh` for 39 additional sel9–sel12 records. All reuse task-instance IDs from v3, and all are distinct run/episode records. Six guarded afterok jobs produce independent oracle and paired detector reports with the existing head and thresholds. The scheduler mock and one-episode table smoke passed. No submission was issued here. Task 80 retry reached playback and wrote partial callbacks.

The paper audit confirmed indirect coupling in development threshold calibration and identical detector inputs for 43,140 trash timesteps with multiple scored cans. On 7,227 of those steps the simulator labels differed but detector scores were equal within 1e−6. See `report/PAPER_METHODOLOGY_AUDIT.md` and the grounding audit script and JSON. Documented the owner-only one-time evaluation commands in `jobs/HELDOUT_FINAL.md`. No reserved evaluations were run and no split, model, or threshold decisions changed.
