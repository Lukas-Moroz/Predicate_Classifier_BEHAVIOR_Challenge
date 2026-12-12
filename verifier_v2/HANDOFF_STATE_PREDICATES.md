# Handoff: object-state predicates (`toggled_on`, then `cooked` / `frozen`)

For a separate agent window. Read `../RESEARCH_ANCHOR_V2.md`, `README.md` (shared data schema) and `RESUME.md` first.
Hard stop: if `toggled_on` labels are not validated by **Tue 2026-12-01 12:00 HST**, write what you found and stop.

## You own
`verifier_v2/data_state/` only. Read and copy freely from `data/scripts/` (OPEN labels from recorded joint state:
the closest template), `data_relational/` (Codex's pose-based INSIDE probe), `../bddl_predicate_coverage/`, and
`../predicate_implementation_audit/`. Never modify other folders, never delete, never commit. Codex works in
`data_relational/` and Claude works in `model/`.

## Goal
Labels for unary object-state predicates in the exact `samples.parquet` schema (see `README.md`; one row per
frame × object × query), so the shared verifier trains on them with no code change.

## Steps
1. **Feasibility (≤ 3 h):** which challenge tasks use `toggled_on` (and `cooked`, `frozen`) in goals or annotated
   skills (e.g. "turn on")? Check whether the raw HDF5 serialized state contains the state variable these
   predicates read in OmniGibson 3.9.2 (`omnigibson/object_states/toggle.py`, `cooked.py`/`heat_source...`,
   `temperature.py`), as OPEN read joint angles. Remember: the state dump holds *awake* objects only, so carry
   values forward. Write `data_state/FEASIBILITY.md` (verified vs assumed).
2. **If feasible:** label `toggled_on` for 3–5 tasks, ~6–8 episodes each (reuse local downloads in `data/raw/` where
   possible; pinned HF revisions as in `data/manifest.json`). Image frame f ↔ raw row f−2 (verified for OPEN);
   re-check on one episode. Crops: reuse `data/scripts` projection. Query text e.g. `"the stove is turned on"`.
   Borderline or unresolvable rows: store the raw state value in `samples_extra.parquet` and give the simulator
   label (the user wants hard examples kept). Use −1 only when the state is truly unknown.
3. **Splits:** whole episodes; one whole task held out. For any episode that also appears in `data/` or
   `data_relational/`, use the SAME split it has there (no cross-predicate leakage).
4. Write `data_state/samples.parquet`, `samples_extra.parquet`, `DATA_REPORT.md` (counts per split × label, versions,
   rebuild commands) and a contact sheet of crops for visual QC.

## Environment
CPU dev node, no GPU, no sbatch (the user submits jobs). Container `/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif`,
python `/opt/conda/envs/behavior/bin/python`, always `--env PYTHONNOUSERSITE=1`. Some KOA CPU nodes lack AVX2 and
can crash with `Illegal instruction`; rerun if that happens.
