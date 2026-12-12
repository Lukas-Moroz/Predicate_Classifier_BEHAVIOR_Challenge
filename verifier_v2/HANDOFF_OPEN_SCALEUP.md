# Handoff: scale OPEN to many more tasks and scenes (owner: a Claude tab)

Why: the OPEN verifier learns familiar kitchens (.975) but on unseen tasks does no better than elapsed time
(`model/experiments/v2_loto/RESULTS.md`). The training set has only 6 tasks in **2 scenes**. Breadth (scenes,
object models, viewpoints) is the most direct lever for generalization.

## You own
`verifier_v2/data_open_v2/` only. The current OPEN builder is in `verifier_v2/data/scripts/` (`run_all.sh`, labels
from recorded joint angles, the corrected bbox-offset sign, depth QC, the f−2 offset check, contact sheets). Copy it,
don't edit it. Read `data/DATA_REPORT.md` first. Never modify other folders, never delete, never commit.

## Goal
Same schema and rules as `data/samples.parquet`, but covering **every challenge task with an `open` goal or an
open/close skill annotation that the pipeline can handle** (target ≥ 15 tasks, ≥ 4 scenes, ≥ 6 object models),
~6 episodes per task.
- **Keep every existing episode's split unchanged.** For new tasks, use whole-episode splits. Episodes that also
  appear in `data_relational/` or `data_state/` must get the same split they have there.
- **Hold out 2–3 whole new tasks** (ideally including an unseen scene) as `test_heldout_task`. Task 11 stays held
  out.
- Near-threshold rows: give them the simulator label and flag them (like `train_sets/open_hard`). Use −1 only when
  the state is truly unknown.
- Joint limits per asset: read them from the asset files as `data/` did. Exclude an object (and document it) rather
  than guess.
- Write `samples.parquet`, `samples_extra.parquet`, `DATA_REPORT.md` (counts per split × label × task × scene),
  `manifest.json` (sha256 of all inputs), and contact sheets. Downloads ≤ 200 GB; pinned HF revisions as in
  `data/manifest.json`.

## Environment
CPU dev node, no GPU, no sbatch (the user submits). Container `/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif`,
python `/opt/conda/envs/behavior/bin/python`, `--env PYTHONNOUSERSITE=1`. Some KOA CPU nodes lack AVX2 and give
`Illegal instruction`; rerun if so. If the build is CPU-heavy, write a Slurm array script (one task per job) for the
user to submit, instead of running everything here.
