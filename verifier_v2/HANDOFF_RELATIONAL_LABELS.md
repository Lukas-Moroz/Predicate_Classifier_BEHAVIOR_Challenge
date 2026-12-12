# Handoff: labels for `inside` and `ontop` (owner: ChatGPT/Codex)

Written 2026-11-30 by Claude Code for the user, who is assigning this workstream to Codex.
Read `../RESEARCH_ANCHOR_V2.md` and `README.md` (this folder) first.

## Why
One shared SigLIP verifier takes (image crop, natural-language BDDL query) → P(true). It is being trained on `open`
now (`data/`, `model/`). `open` is only ~4% of goal atoms in the 100 challenge tasks. **`inside` (~50%) and `ontop`
(~17%) together cover about two-thirds** (`../bddl_predicate_coverage/results/all_combinations.csv`).
Your job: produce labeled samples for these two predicates in the SAME format, so the same model trains on them
with no code change.

## You own
`verifier_v2/data_relational/` only. Do not modify `data/`, `model/`, `encoder/`, `chain/`, `../predicate_training_pilot/`
or any earlier audit; read and copy from them freely. Do not commit. Claude agents are working in the other folders.

## Environment
- Dev node: CPU only, no GPU, no `sbatch`; Hugging Face downloads work. The user submits GPU jobs from a KOA login
  shell over SSH. Prepare GPU jobs as `.sbatch` files and CPU-test what you can.
- Container `/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif` (OmniGibson 3.9.3 built in), python
  `/opt/conda/envs/behavior/bin/python`, always `--env PYTHONNOUSERSITE=1`. Repo checkout = OmniGibson 3.9.2 (legacy
  predicates). Challenge docs recommend 3.9.2 for replay. GPU partition `kill-shared`, `--gres=gpu:NV-RTX5000:1`.
- **Isaac Sim replay needs a GPU.** Anything that steps or restores the simulator must be a GPU job.

## Known facts and pitfalls (verified earlier unless marked)
1. `../predicate_implementation_audit/training_data_requirements.md` is the prior plan. Read §0–§5.
2. **Official `replay_obs.py` uses `include_contacts=False` → `gm.VISUAL_ONLY` → `ontop`/`touching`/`nextto` are
   always False.** Replay with `include_contacts=True` for `ontop`.
3. `inside` = object A's bounding-box center inside B's annotated cavity/volume. It does not depend on contacts.
   It may be computable **offline** (CPU) from recorded object poses + container geometry, like `open` was from joint
   angles. **Check this first.** The raw HDF5 stores serialized state of *awake* objects only, so carry poses forward.
   Container cavity metadata may sit in encrypted USDs; `misc/metadata.json` is readable. Unverified.
4. Version: some raw recordings may come from a different OmniGibson version (a report says 3.8.0; not verified by
   Claude). Record the version per episode and use one pinned evaluator version.
5. Image frame f ↔ raw state row f−2 for head RGB (verified for `open` in 8/8 episodes, `data/DATA_REPORT.md`).
   Re-check for relational transitions.
6. Simulator truth ≠ visual truth: `inside(A, closed_fridge)` is True but invisible. Mark such rows `flags` with
   `not_visible` and/or `label=-1`. Never fabricate; unknown stays −1.
7. Reusable code: `data/scripts/` (crop projection with the corrected bbox-offset sign, offsets, depth QC, splits) and
   the already-downloaded episodes in `data/raw/` (tasks 0002, 0008, 0011, 0025, 0067, 0070). Task 67 has
   `inside(tupperware, fridge)`.

## Output contract (must match exactly)
- `data_relational/samples.parquet` with the columns in `README.md` (same as `data/samples.parquet`), plus a sidecar
  `samples_extra.parquet` keyed by `sample_id` (role target/distractor, provenance, margins, visibility).
- `predicate` ∈ {`inside`, `ontop`}; `args` = `"A,B"` (sim object names); `object_category` = `"A_cat,B_cat"`.
- Crop: projected union box of A and B (with padding), `crop_source="sim_projected"` (oracle upper bound).
- `query_text`, e.g. `"the tupperware is inside the fridge"`, `"the plate is on top of the table"`.
- Negatives: the same pair before placement, A with other plausible containers/surfaces in view.
- Splits by whole episode; keep a whole held-out task (`test_heldout_task`) where possible; no episode in two splits.
- `DATA_REPORT.md`: tasks, counts per split × label, versions, what is verified vs assumed, rebuild commands.

## Milestones
1. **Feasibility, first few hours:** can `inside` be labeled offline from recorded poses with the exact OmniGibson
   rule? Validate on task 67 against the "place in" skill annotation and the final-frame goal. Write
   `data_relational/FEASIBILITY.md`.
2. **`inside` labels** on 3–6 tasks (start with already-downloaded ones, then add `inside`-heavy tasks).
3. **`ontop`:** a contact-enabled replay GPU job (`.sbatch` + CPU-tested setup), submitted by the user.

Deadline pressure: the user's papers are due ~2026-12-10. Usable `inside` labels within ~1–2 days are worth more
than a complete pipeline later.
