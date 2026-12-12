# KOA overnight queue · 2026-12-02

Run `bash verifier_v2/OVERNIGHT_JOBS.sh` from a KOA login shell. The launcher logs job IDs in `overnight/submissions.log` and runs `squeue`. If submission stops partway through, use the recorded job IDs when resuming the missing stages. The fetch job requires access to pinned Hugging Face recordings and a readable `~/.cache/huggingface/token` on its compute node. Check disk capacity for roughly 100 GB of raw inputs plus features and outputs.

| Job | Work and purpose | Estimated job-hours | Depends on |
|---|---|---:|---|
| Existing 15711152 | Clear CUDA detector extractor's node exclusions | Existing allocation | Existing |
| Existing 15711153 | Score detector rollout features | Existing allocation | 15711152 |
| ov-fetch | Stage up to 20 raw/media episodes per development task | 1–4 CPU | — |
| ov-build | 26-task CPU array, state extraction, OPEN labels, projected crops and depth flags | 13–39 CPU total | ov-fetch |
| ov-assemble | Publish expanded development samples, check reservation, hash tables | 0.3–2 CPU | ov-build |
| ov-base | Frozen base SigLIP feature extraction | 3–7 GPU | ov-assemble |
| ov-so400m | Matched larger encoder for size comparison | 17–40 GPU | ov-assemble |
| ov-loto-base | Task-held-out cross-validation with strict thresholds | 20–48 CPU | ov-base |
| ov-loto-so400m | Matched cross-validation on larger embeddings | 20–48 CPU | ov-so400m |

Seven new submissions, 32 job instances including the array, roughly 20–47 GPU job-hours and 54–141 CPU job-hours. These are allocation runtimes before core multiplication. Queue latency, partition wall-time limits, and effective extraction rates can change the schedule. The larger encoder is expected to supply more than 12 GPU-hours by itself. The all-task coverage goal remains open. New OPEN categories still require versioned joint and crop proofs, TOGGLED_ON and thermal predicates need expanded builders, and relationship replay needs per-task archived assets and atom validation. Expanded last-four-layer fine-tuning also remains open.

See `overnight/DESIGN.md` and `overnight/HELDOUT_V3.md`. The launcher uses the development pool only. The owner controls the legacy one-time held-out evaluations separately.

Local verification reproduced the 14-task reservation from inventory metadata and checked 218 inherited episode splits for consistency. The CPU proof on two cached task-14 episodes produced 3,925 candidate rows with matching depth records and confirmed f−2 indexing. This validates the supported fridge path on those episodes. Full-pool CPU builds, CUDA extraction, LOTO and actual queue admission remain unverified. The seven-job dependency graph passed a mock Slurm test.
