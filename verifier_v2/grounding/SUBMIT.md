# grounding: how to submit the GPU detection job

What it does: runs the selected open-vocabulary detector (see `RESULTS.md`, `DETECTOR.json`) over every unique frame
of `train_sets/{open_hard,inside_v2,toggled_v1}` (84,146 frames), then writes a detector-crop copy of each
`samples.parquet` (same schema, `crop_source="detector"`, no row dropped, `no_detection*` flags).
CPU-verified: `cpu_verify/final_selected/` (50 rows, identical `run_detect.sh` path, selected τ/rule, all rows kept) and
`cpu_verify/mechanics2_tau0.1_top1/` (exercises the no_detection path). `cpu_verify/attempt1_failed_flags_attr_bug/` = first
attempt, failed in the crop step (pandas `.flags` attribute bug, fixed); its detection cache is reused by the later two.

## 1. Submit (KOA login shell)

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding
squeue -u "$USER" -n vv2-grounding            # nothing of ours queued already
ls dev_sample/eval/summary.json               # the frozen selection (tau, pair rule) must exist
# recommended: one job per dataset, in parallel (independent caches, no shared state)
for ds in open_hard inside_v2 toggled_v1; do sbatch --export=ALL,DATASETS=$ds detect.sbatch; done
# or a single job for all three:
# sbatch detect.sbatch
```

Resources per job: `kill-shared`, 1x `gpu:NV-RTX5000:1`, 8 CPUs, 32G, 12 h limit, `--requeue`.
Throughput on the RTX 5000 has NOT been measured (no GPU here); the estimate is 5-10 frames/s
(open_hard 56,469 frames ≈ 1.5-3 h; inside_v2 24,163 ≈ 0.7-1.3 h; toggled_v1 9,905 ≈ 0.3-0.6 h).

## 2. Monitor

```bash
tail -f runs/slurm-vv2-grounding-<JOBID>.log
cat runs/<JOBID>/smoke.json                   # CUDA smoke: gpu name, s/frame, top-1 box diff vs CPU fp32
ls cache/owlv2_cfd3195b/<dataset>/chunks | wc -l   # finished 1000-frame chunks
```
The job fails early (exit 3) if the CUDA smoke fails (no GPU, offline load, or decode problem).

## 3. If preempted / timed out / failed
Resubmit the same command. Finished chunks are skipped (`detect_frames.py` checks that the cache config — detector
revision, prompts, frame list — is identical and refuses to mix otherwise). A finished `detector_sets/.../<dataset>`
is never rewritten. An "Illegal instruction" on a CPU without AVX2 → just resubmit.

## 4. Outputs
- `cache/owlv2_cfd3195b/<dataset>/` — frame-level detections (top-10 boxes per noun, score ≥ 0.01), `DONE.json`.
- `detector_sets/owlv2_cfd3195b/<dataset>/samples.parquet` — detector-crop table for the model pipeline;
  `detector_extra.parquet` (selected boxes, scores, oracle crop for audits); `manifest.json` (sha256s, tau, rule).
- `runs/<JOBID>/` — frozen code copy + sha256, smoke.json, nvidia-smi, per-dataset logs.

## 5. Next step (experiment 3, not part of this folder)
Point the model pipeline at `detector_sets/owlv2_cfd3195b/<dataset>/samples.parquet` (same schema, different sha →
its own feature dir), extract SigLIP features, and rerun the SELECTED v3 model's LOTO with detector crops instead of
oracle crops. Reported quantity (PROTOCOL_V3 §3): ΔLOTO balanced accuracy, detector minus oracle.

## 6. Re-run the CPU verification (dev node, no sbatch)
```bash
bash cpu_verify.sh <tag>        # -> cpu_verify/<tag>/{run,cache,sets}; ~35 frames, 20-40 min on a busy node
```
