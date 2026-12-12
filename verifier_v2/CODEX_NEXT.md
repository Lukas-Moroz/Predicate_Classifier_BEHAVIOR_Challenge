# CODEX_NEXT.md: remaining work, plan for Codex (written 2026-12-02 by Claude, the lead)

Work in `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/`.
The owner (Lukas) submits all Slurm jobs from the KOA login shell. You prepare scripts, run small CPU checks
(< 30 min each), read results and write reports. **All hard rules and KOA lessons in `CODEX_OVERNIGHT.md` still
apply.** Read it first, then `RESUME.md` from "OVERNIGHT RESULTS 2026-12-01" to the end.

## Deliverable rules (every phase)
- Each phase that needs Slurm ends with **one** script `jobs/PHASE<N>_<name>.sh` (bash -n clean, `--parsable` + `afterok`
  chains, a submissions-log guard so it can't be run twice, `squeue -u $USER` at the end) and a 5-line
  `jobs/PHASE<N>_<name>.md` (what / why / est. hours / depends on). Then tell the owner the single command to run.
- Each finished phase appends a dated section to `RESUME.md`: built, queued, results, **unverified**.
- Pre-register (DESIGN.md) before any new experiment runs. Strict thresholds + AUROC. LOTO-only model selection.
- Never evaluate held-out tasks (old set 11, 82, 83, 85, 86, 89; new set in `overnight/HELDOUT_V3.md`).

## State at hand-off (2026-12-02 evening)
- Codex overnight chain (`OVERNIGHT_JOBS.sh`): ov-fetch done, ov-build array 0-25 done (logs in `overnight/logs/`;
  the "fuse-overlayfs Cleanup error" at the end of each log is harmless apptainer noise; confirm outputs exist).
  Next in chain: ov-assemble → ov-base / ov-so400m features → ov-loto-base / ov-loto-so400m.
- `open_v2_so400m` LOTO (job 15716462) running. Rule pre-registered in `model/experiments/open_v2_so400m/DESIGN.md`.
- Rollout rescoring `oracle_v3` done: `rollout_eval/SCORES_V3_oracle_v3.md` (85 episodes). Detector-crop scoring
  (15711152 → 15711153) should be done or close.
- Thursday headline already in hand: open_v2 frozen base LOTO, strict bacc .879 / AUROC .939, 23/24 tasks beat elapsed.

---

## PHASE 0 (CPU, now; ~1 h): watch the queue, fix breaks
1. For every job in `OVERNIGHT_JOBS.md`, `open_v2_so400m`, and `rollout_eval/` chains: does the expected output exist,
   did the log end cleanly? Write `jobs/STATUS_<date>.md` (one line per job: ok / failed + reason / pending).
2. Failed job → fix the script in a new file (never edit result folders), add a resubmit line to `jobs/PHASE0_fix.sh`.
   Typical causes: OOM (WORKERS=3, 120G), Illegal instruction (resubmit, resumable), time limit (resume, longer `-t`),
   render failure (rendering jobs only: exclude that node).

## PHASE 1 (CPU; Thursday slides support; before Thu 08:00)
1. When `open_v2_so400m` LOTO finishes: run its `report.py`; apply the pre-registered rule exactly
   (≥ +0.01 strict bacc on C_mlp256_do0.5_wd0.01_ep20 vs base AND ≥ 16/24 folds). Write VERDICT.md. No re-tuning.
2. Rollout summary `report/ROLLOUTS_ONE_PAGE.md`: from SCORES_V3_oracle_v3 and the detector-crop scores, per task:
   episodes, AUROC, FPR, TPR, oracle vs detector crops. Label everything EXPLORATORY (rollouts are test-only).
3. Figure fixes in `report/figs/` (write new files `*_v2.png`, keep the old ones): fig a y-label "held-out task" →
   "left-out task (LOTO)"; fig b legend must name the v3_joint datasets, not "open_hard".
4. `report/THURSDAY_SLIDES.md`: 6–8 slides of text + which figure goes where. Headline = open_v2 23/24. Then size
   ablation (AUROC vs strict bacc), finetune (+.035 open_v2; +.174 open_hard), failure modes (calibration, grounding),
   rollouts (shadow mode, exploratory), plan to 100 tasks. Plain numbers, no new claims.

## PHASE 2 (Slurm + CPU; the all-100-task expansion; Dec 3–7)
Highest value first. Each item: prove on 1 episode on CPU with a contact sheet → batch array → builder → append to a new
pool folder (`data_all_v1/`) → features (base, then so400m) → LOTO.
1. **OPEN expansion (overnight chain)**: when ov-loto-* finish, run `overnight/report.py`; compare to open_v2 with the
   same strict rule. Then 20 episodes per OPEN task (stage more episodes through the same `overnight/open_v3` pipeline).
2. **OPEN for excluded categories** (oven, washer, toolbox, laptop, door, car, sliding door, recycling bin, countertop):
   joint rules + limits + projected boxes; contact sheet per category; owner eyeballs the sheets before batching.
3. **Class A state predicates** across all tasks that use them (toggled_on, plus any other joint/state-only predicate the
   inventory finds). Reuse `data_state/`.
4. **Class B relational** (inside, ontop, nextto, under, touching): replay arrays via `data_relational/replay_relations*.sbatch`
   for every task whose goal uses them, unseen scenes first; builders with the truth-label rule (`build_relational_v2.py`,
   ontop_v2). Vulkan crashes: resume-from-partial, render-node excludes only here.
5. **Class C** (filled, cooked, ...): feasibility note only unless trivial. Don't build.
6. **Joint training**: one model over every predicate pool (base + so400m frozen heads), LOTO by task, per-predicate strict
   bacc + AUROC + per-task table. Then the finetune_v2 recipe (last4, lr 1e-5, warmup smoke 30 steps) on the joint pool.
   Pre-register both. This is "the best classifier on BEHAVIOR data".

## PHASE 3 (CPU; rollout analysis; Dec 5–8)
Offline "with vs without the verifier" on the π0.5 rollouts (shadow mode, never trained on):
1. Episode-level: does the verifier's final-frame (and last-N-frames) prediction agree with the simulator's BDDL success?
   Confusion table per task; precision of "verifier says done".
2. Event-level: latency from true predicate flip to verifier flip; false-completion rate (verifier says done while sim says not).
3. Counterfactual stopping: if the robot stopped when the verifier said goal-satisfied, how many failures are caught /
   how many successes are cut short. Report as exploratory.
Score the extra rollouts (sel9–sel12) with `rollout_eval/submit_after_rollouts.sh` first (one job script).

## PHASE 4 (owner decision only; Codex prepares, never runs)
One-time held-out evaluations. Write `jobs/HELDOUT_FINAL.md` listing the exact three commands and which frozen model
each one tests; the owner runs them once, after Phase 2 model selection is final:
`finetune_v2/heldout_gpu.sbatch HELDOUT_CONFIRM=yes`, `spatial_loto/final_m2.sh final --i-confirm-m2`,
`open_v2_heldout/run.sh final --i-confirm-heldout`. Add a 4th for the Phase 2 joint model on HELDOUT_V3, same pattern
(protocol file first, confirm flag).

## PHASE 5 (CPU; report draft, Dec 8–10)
`report/REPORT_DRAFT.md`: data (labels = sim truth, flags, coverage table over 100 tasks), method, LOTO protocol + strict
thresholds, results (OPEN, size ablation, finetune, joint model, held-out once), failure analysis, rollouts (Phase 3),
limitations. Every number links to its results file.

---
## Stop rule
After each phase, print: the next command the owner must run, est. GPU/CPU hours, and anything the owner must decide.
If a decision changes scope, labels, held-out sets or protocol, stop and ask instead of choosing.
