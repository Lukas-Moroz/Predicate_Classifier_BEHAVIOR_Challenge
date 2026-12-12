# rollout_eval: what to submit (GPU) and what to run on the dev node

Tables are already built (`tables/oracle_v1`, CPU). Nothing below has run on a GPU; CPU-verified pieces are listed in README.md §6.
Everything is resumable; resubmit the same command after preemption. "Illegal instruction" = node without AVX2: rerun.

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
```

## 1. Oracle crops: SigLIP features (needed for everything; ~11.3k visible rows)
```bash
sbatch extract.sbatch tables/oracle_v1/samples.parquet
# optional: also embed the not_visible rows (full-frame crops; 32.1k rows total)
# sbatch --export=ALL,EXTRA=--include-not-visible extract.sbatch tables/oracle_v1/samples.parquet
```
`extract.sbatch` -> `run_extract.sh` -> `extract_features_jpeg.py` (1x RTX 5000, 8 CPUs, 32G, 2 h limit, `--requeue`).
This is the JPEG twin of `model/run_pipeline.sh extract`: `model/extract_features.py` decodes mp4 only and
`model/common.load_samples` rejects `split='rollout'`, so `SAMPLES=<table> model/train.sbatch extract` does NOT work here.
Same encoder, same SigLIP preprocessing (parity vs the cached training features: max |diff| 8.7e-6, README §6).
Output: `features/<table-sha16>_vis/features.pt` (+ `DONE.json`); logs in `logs/slurm-roll-extract-<JOB>.log`, `logs/runs/extract_<JOB>/`.
Current tag for `tables/oracle_v1`: `features/$(bash pyrun.sh extract_features_jpeg.py --samples tables/oracle_v1/samples.parquet --print-dir)`.

## 2. Detector crops (grounding path), optional second variant
```bash
sbatch detect.sbatch                                  # TABLE defaults to tables/oracle_v1 -> detections/oracle_v1, tables/detector_v1
# when it is done:
sbatch extract.sbatch tables/detector_v1/samples.parquet
```
OWLv2 (`grounding/detector.py`, selected tau 0.01 / pair rule top1, unchanged) over ALL 13,758 head frames (unique JPEGs, including those the oracle calls
not_visible: the detector is non-privileged). **Throughput on the
RTX 5000 is unmeasured** (CPU: 14.6 s/frame, so CPU is not feasible); at the 5-10 frames/s the grounding team estimated this is 0.5-1 h.
`detect.sbatch` writes `tables/detector_v1/` (same sample_ids/rows, `crop_source='detector'`, `no_detection*` flags). Caveat: one detector
box per noun per frame, so the three `can of soda` atoms of picking_up_trash share one crop.

## 3. Score on the dev node (CPU, no sbatch), once features exist
```bash
F=features/<tag from step 1>            # directory containing features.pt
OMP_NUM_THREADS=3 bash pyrun.sh score_rollouts.py --table tables/oracle_v1 --features $F \
    --head heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt --out scores/oracle_v1_v3joint_A_mlp256
# detector variant
OMP_NUM_THREADS=3 bash pyrun.sh score_rollouts.py --table tables/detector_v1 --features features/<detector tag> \
    --head heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt --out scores/detector_v1_v3joint_A_mlp256
```
`scores/<out>/summary.md` holds all tables (exploratory banner included). New rollouts later: `bash pyrun.sh build_tables.py --out tables/oracle_v2`
(only DONE episodes are used; running ones are skipped) and repeat steps 1 and 3 (features are tagged by table sha).

## 4. Re-fitting the head (already done, 2.5 min, 3 threads)
`OMP_NUM_THREADS=3 bash pyrun.sh fit_head.py --threads 3 --out heads/<new name>.pt` (refuses to overwrite; no held-out evaluation, nothing
written in v3_joint). When the M2 model is chosen: pass its checkpoint (`v3_selected.pt`-style) to `--head`, or a `--head-callable file.py:fn`
for spatial heads.
