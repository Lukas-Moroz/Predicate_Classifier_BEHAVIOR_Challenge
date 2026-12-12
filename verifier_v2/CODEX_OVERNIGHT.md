# CODEX_OVERNIGHT.md: instructions for Codex (2026-12-02 night)

You are working in `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/`.
The owner is asleep. Your deliverable: **a ready-to-run `OVERNIGHT_JOBS.sh` that keeps the KOA GPU and CPU queues
full for 12+ hours with useful work**, plus the code/data those jobs need. It is better to queue too much than too little.
You cannot submit Slurm jobs; the owner runs the script in the morning/night. Do the CPU prep work yourself (small, < 30 min
each, never on held-out labels).

## Read first (in this order)
1. `RESUME.md`: read the sections from "DECISION 2026-12-02 (user): SCOPE = ALL 100 TASKS" back to "OVERNIGHT RESULTS 2026-12-01".
   Older sections only when needed.
2. `coverage/` (inventory + held-out proposal + phase plan, possibly incomplete; a Claude subagent was writing it).
3. `data_open_v2/DATA_REPORT.md` (how OPEN labels were scaled to 28 tasks), `data_relational/DATA_REPORT.md` + `CLAUDE_NOTES.md`
   (INSIDE/ONTOP replay pipeline), `data_state/` (toggled_on), `README.md` (samples.parquet schema).

## Goal (owner decision 2026-12-02)
Label ALL 100 BEHAVIOR tasks for every predicate obtainable from simulator state, train on all of them, and find the best
classifier on BEHAVIOR data. Presentation is Thursday morning (checkpoint only). Report Dec 10 (the full result).

## Hard rules (do not break)
- **Labels = simulator truth** at the aligned frame (frame f ↔ raw state row f−2). −1 only if truly unknown. Visibility,
  near-threshold, flicker, referent ambiguity = FLAGS, never label changes. Training filters are separate from labels.
- **Held-out tasks**: 11, 82, 83, 85, 86, 89 stay `test_heldout_task` forever. Before building ANY new labels, finalize a new
  reserved held-out set: use `coverage/HELDOUT_V3_PROPOSAL.md` if it exists, else write it yourself (about 10-15% of tasks,
  stratified by scene and predicate, at least one unseen scene, fixed seed, rule written down first). Every builder must
  assign those tasks `split=test_heldout_task`. Never compute metrics on held-out rows. No job you write may evaluate them.
- **Never delete or overwrite** existing datasets, features, results or logs. New work goes in new folders/files.
  Existing splits of existing episodes must not change (assert it, as data_open_v2 did).
- Pre-register any new experiment in a DESIGN.md before running it; model selection by leave-one-task-out only;
  report strict thresholds (threshold for a fold chosen on the other folds) + AUROC.
- Do not commit or push.

## KOA job lessons (bake these into every sbatch)
- `unset APPTAINER_BIND SINGULARITY_BIND`; container `behavior.sif` with `--writable-tmpfs`, `OMNI_KIT_ACCEPT_EULA=YES` for OmniGibson.
- GPU: `--partition=gpu,kill-shared`, try `--account=uh` and fall back without it (see `submit_night.sh` `sub()`). GPUs are NV-RTX5000.
- Make every job resumable (chunked outputs, skip finished work) and `--requeue`; kill-shared jobs get preempted.
- **Only rendering (OmniGibson/Vulkan) jobs** may exclude nodes that failed to render (gn-16-18-00, gn-16-26-00, gn-16-30-00 failed
  once on 2026-12-01 09:07, probably transient). Never add node excludes to CUDA-only jobs (that stalled jobs for a day).
- CPU "Illegal instruction" = old node without AVX2: the job exits; make it resumable so a resubmit continues.
- Memory: LOTO over ~250k rows needed > 16 GB per worker (open_v2 OOM twice); use WORKERS=3 with 120G, or less.
- Replays: Vulkan crash after ~55 min happened; restart-safe dirs and resume-from-partial exist in `data_relational/` (reuse them).
- Shared CPU partition is congested: prefer several modest jobs (≤ 12 CPUs, ≤ 64G) over one huge one; use `shared,kill-shared`.

## Work list (priority order; go as far as you can)
1. **Unstick the queue.** Job 15711152 (rollout detector-feature extraction, CUDA only) was submitted with a node exclude and is stuck;
   put this line at the top of OVERNIGHT_JOBS.sh: `scontrol update JobId=15711152 ExcNodeList=` (its scorer 15711153 follows automatically).
2. **Inventory + held-out set** (if `coverage/` is incomplete): for all 100 tasks, which predicates are in the goal, episodes available,
   already labelled or not, label difficulty class: (A) joint/state only (open, toggled_on, ...), (B) needs pose replay (inside, ontop,
   nextto, under, touching), (C) particles/other (filled, cooked, ...) with a feasibility note. Finalize the new held-out set.
3. **Class A expansion (cheapest, biggest):**
   a. more episodes per already-covered OPEN/toggled task (aim ~20 per task) via the data_open_v2 pipeline (`scripts/`, `run_tasks.sbatch`);
   b. OPEN for the excluded object categories (oven, washer, toolbox, laptop, door, car, sliding door, recycling bin, countertop):
      add joint rules / limits / projected boxes, prove on 1 episode per category on CPU with a contact sheet, then batch jobs;
   c. toggled_on and any other class-A predicates across all tasks that have them.
4. **Class B expansion:** replay array jobs (`data_relational/replay_relations*.sbatch`) for more tasks/episodes, highest value first
   (tasks with inside/ontop goals, unseen scenes), then builders (truth-label rule, as `build_relational_v2.py` / ontop_v2).
5. **Downstream chains (afterok):** SigLIP base feature extraction for each new dataset (`model/train.sbatch extract <samples.parquet>`;
   expect ~57 img/s), then LOTO over the expanded pools (reuse `model/experiments/open_v2_loto` / `v3_joint` code by import), then the
   finetune recipe (`model/experiments/finetune_v2`, last4 lr1e-5 epoch 1) on the expanded OPEN set. Size memory per the lessons above.
6. **Write `OVERNIGHT_JOBS.sh`** (bash -n clean): every submission above, dependency-chained with `--parsable` + `afterok`, printing job ids,
   plus `squeue` at the end; and `OVERNIGHT_JOBS.md` (one line per job: what, why, est. hours, depends on). Queue more than fits in 12 h.
7. Append a short dated section to `RESUME.md` ("CODEX OVERNIGHT 2026-12-02"): what you built, what's queued, what's unverified.

## Not yours tonight
- Do not run the held-out evaluations (`finetune_v2/heldout_gpu.sbatch`, `spatial_loto/final_m2.sh final`, `open_v2_heldout/run.sh final`).
  They are the owner's one-time decisions.
- Do not edit `model/experiments/*` result folders, `rollout*/` runs, or `train_sets/*` in place.

When you stop, print: the path of OVERNIGHT_JOBS.sh, the number of jobs and est. GPU/CPU hours, and anything the owner must decide.
