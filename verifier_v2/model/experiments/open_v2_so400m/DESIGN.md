# open_v2_so400m: encoder-size ablation on open_v2 (pre-registered, written before any so400m open_v2 result exists)

Question: on the open_v2 LOTO benchmark (24 pool tasks, all sampled frames, oracle crops), does the larger frozen SigLIP
encoder (so400m-patch14-384, 1152-d) beat the base encoder (base-patch16-384, 768-d) when EVERYTHING ELSE is identical?

## What is identical to open_v2_loto (base run, finished: model/experiments/open_v2_loto)
- Data: train_sets/open_v2/samples.parquet (sha 868c803f...), same 389,898 rows, same oracle crops, same splits,
  same usable-row filter; held-out tasks never read (loto_v3 / report assert it).
- Feature code: model/extract_features.py (same decode, crop, preprocessing, text template, counterpart query
  "is closed"), fp32, run through pipeline_so400m.sh = copy of model/run_pipeline.sh with ONLY: so400m ENCODER.json
  (experiments/spatial/encoders/so400m, pinned revision 9fdffc58), own feature root, cuda batch 32 (memory).
- LOTO: loto_open_v2_so400m.py imports open_v2_loto/open_v2_patch.py unchanged -> same 7-fit grid (14 configs incl. ep5
  snapshots), same 24 folds, same selection rule (loto_v3 cmd_select), threads 3. Only the feature source differs.
- Fewer CPU workers (2 vs 3) because inputs are 1.5x larger; workers do not change results (threads fixed at 3).

## Pre-registered outputs and reading (report.py -> REPORT.md, report.json)
1. Per config present in both runs: mean-fold STRICT balanced accuracy (threshold per fold chosen on the other 23
   folds, logic = strict_threshold/open_v2), pooled-OOF bacc (as published), mean-fold AUROC; paired per-fold deltas
   (so400m - base) and the number of folds where so400m is better.
2. The selected config of each run (each selected by its own LOTO selection) and their strict verdicts
   (gap vs strict elapsed >= 0.05 and ahead in >= 20/24 folds).
3. Reading rule, fixed now: "so400m helps" iff, for the base-selected config C_mlp256_do0.5_wd0.01_ep20 compared
   same-config, the mean paired delta in strict bacc is >= +0.01 AND so400m is better in >= 16/24 folds; AUROC delta
   reported alongside. Otherwise "no evidence that encoder size helps on open_v2". Other configs are supporting detail.
4. Not a held-out evaluation. Exploratory with respect to M2 (M2 model already selected elsewhere).

## Cost
GPU: 389,898 crops at ~9.8 img/s (so400m fp32 batch 32, RTX 5000, spatial job 15697134) ~= 11.1 GPU-h; job asks 16 h,
resumable. CPU LOTO: base run took 3 workers/120G; so400m ~1.5x per fit, 2 workers -> est. ~20-30 h wall; job asks 36 h,
resumable (resubmit continues).
