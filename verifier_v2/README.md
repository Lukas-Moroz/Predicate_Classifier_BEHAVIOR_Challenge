# verifier_v2 — shared SigLIP predicate verifier (multi-task OPEN first)

Created 2026-11-30 by Claude Code at the user's explicit request (user asked Claude to build toward a
submittable GPU training job; this supersedes the audit-only role for this folder only).
Does NOT modify `../predicate_training_pilot/` (Codex's work) or any earlier audit. Read-only use of those is fine.

## Research question (simplified scope, agreed with user 2026-11-30)
Can a frozen-SigLIP classifier, given an image (object crop) and a natural-language BDDL query,
predict whether the predicate is true, and does it generalize to tasks it never trained on?
First predicate: `open`. `inside`/`ontop` are stretch goals (need simulator replay).
Deadlines: presentation Thu 2026-12-03, papers ~2026-12-10.

## Environment facts
- This dev node (cn-03-33-02): no GPU, no sbatch/squeue; internet (Hugging Face) works.
  The user submits sbatch jobs from the KOA login node.
- Container: /mnt/lustre/koa/scratch/lmoroz/og/behavior.sif ; python /opt/conda/envs/behavior/bin/python ;
  always `--env PYTHONNOUSERSITE=1`. Image has torch 2.7.0+cu128 but NOT transformers.
  A read-only selective overlay of transformers 4.53.2 / huggingface_hub 0.34.4 / tokenizers 0.21.1 from
  /mnt/lustre/koa/scratch/lmoroz/og/pi05/openpi-comet-b1k/.venv/lib/python3.11/site-packages was verified to work
  (see ../predicate_training_pilot/experiments/siglip_open_v1/{train.sbatch,selective-dependency-check.log}).
- GPU target: Quadro RTX 5000 16 GiB, partition kill-shared, gres gpu:NV-RTX5000:1.

## Subfolders (one owner each — do not write into another owner's folder)
- `encoder/`  — SigLIP checkpoint download, pinning, load checks.
- `data/`     — multi-task OPEN inventory, downloads, labels, crops → `data/samples.parquet`.
- `model/`    — feature extraction, shared head, training, evaluation, sbatch.
- `data_relational/` — `inside` / `ontop` labels in the same schema. **Owned by ChatGPT/Codex**
  (see `HANDOFF_RELATIONAL_LABELS.md`).
- `chain/`    — 3-job chained GPU runs with a `claude -p` review step (Claude Code).

## Shared encoder
`google/siglip-base-patch16-384` (image 384x384, ~0.2B params). Path recorded in `encoder/ENCODER.json`
as {"model_id","revision","snapshot_path","sha256":{file:hash}}.

## Shared dataset interface: `data/samples.parquet` (one row per (frame, camera, query))
| column | type | meaning |
|---|---|---|
| sample_id | str | unique |
| task_id, task_name | int, str | BEHAVIOR task |
| scene | str | scene model |
| episode_id | int | whole-episode unit for splits |
| frame | int | published video frame index |
| camera | str | e.g. head |
| video_path | str | absolute path to the RGB mp4 |
| crop_x0, crop_y0, crop_x1, crop_y1 | int | native-resolution crop box (oracle/simulator-projected = upper bound); full frame if no crop |
| crop_source | str | "sim_projected" or "full_frame" |
| predicate | str | e.g. open |
| args | str | grounded object names, comma-separated (e.g. fridge_dszchb_0) |
| object_category | str | e.g. fridge, cabinet |
| query_text | str | natural-language query, e.g. "the fridge is open" |
| label | int | 1 true, 0 false, -1 unknown/uncertain (never silently converted to 0) |
| flags | str | QC flags, "" if clean |
| t_seconds, phase_name | float, str | for BASELINES ONLY — never model inputs |
| split | str | train / val / test_episode / test_heldout_task |
