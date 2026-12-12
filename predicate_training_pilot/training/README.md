# Cabinet OPEN RGB pilot

The trainer predicts the left and right door states of `top_cabinet_tynnnw_1` from a 128 × 128 head-camera RGB frame. In OmniGibson, BDDL `open` maps to the `Open` object state. This asset uses the default one-sided rule with both revolute joints opening in the positive direction. Each door is open strictly above 5% of its joint range, approximately 5.5°. The cabinet is open if either door is open. The RGB cabinet score is the maximum door score, so thresholding it at 0.5 implements this OR rule. The loader verifies the reconstructed combined labels against both raw serialized states and the QC index.

The CNN uses fixed non-overlapping 2 × 2 average pooling on its 8 × 8 features. This preserves the original 4 × 4 output and avoids the adaptive pooling backward call that failed on CUDA in job 15668818. Strict deterministic algorithms stay enabled.

## Dataset and evaluation

The loader uses `index_qc.parquet` and verifies the published split in `../data/splits.json`. A published RGB frame `f` uses raw state row `clip(f−2)`. The original frame−1 row is retained in exports as `raw_row`; `raw_row_visual` is the row used for training and labels.

| Split | Episodes | Raw frames | Visible, unflagged frames | Visible, unflagged door-skill frames |
| --- | --- | ---: | ---: | ---: |
| Train | 1600, 1601, 1603, 1605, 1606, 1609 | 20,914 | 13,751 | 7,187 |
| Validation | 1604 | 3,470 | 2,223 | 948 |
| Test | 1602, 1607, 1608 | 9,732 | 6,340 | 3,188 |

RGB training and baseline fitting exclude the 91 uncertain and 7,072 out-of-view training frames, with overlap between flags. All 146 uncertain frames across the three splits are excluded from primary metrics. Reports include all unflagged frames, the visible subset, and the visible subset within annotated open/close-door skills. Visibility uses the QC projection rule. The projected cabinet center must be in frame or at least 25% of the projected box must be in frame. This rule cannot detect occlusion or verify each door is visible.

- Majority uses training-set open rates per target. Task phase uses training-set open rates in 20 equal bins of normalized episode progress. The latter uses the recorded episode duration and is an offline baseline. Both baselines fit only the frames available to the CNN and use identical evaluation masks.
- Checkpoint selection uses cabinet balanced accuracy on visible, unflagged validation door skills. Ties keep the earlier epoch. The test set is evaluated after checkpoint selection.
- Separate transition metrics match evaluated prediction flips one-to-one to same-direction raw events within ±0.5 s. A predicted flip needs two adjacent visible RGB samples. Raw events are eligible when bracketed by visible RGB samples. This diagnostic includes transition-flagged samples and reports coverage, precision, recall, and F1 separately for opening and closing for each target and method.

## Run on KOA

From an authenticated KOA login shell, start with one short CUDA smoke job.

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/predicate_training_pilot/training
smoke_job=$(sbatch --parsable --time=00:10:00 train.sbatch smoke)
smoke_job=${smoke_job%%;*}
printf '%s\n' "$smoke_job"
```

Check the recorded job state and optimizer update once that job finishes.

```bash
sacct -X -j "$smoke_job" -o JobID,State,ExitCode,Elapsed,AllocTRES,NodeList
cat "runs/qc-smoke-$smoke_job/results/optimizer_update.json"
```

After the smoke shows `COMPLETED`, one CUDA optimizer update, and a changed parameter, submit exactly one full training job.

```bash
sbatch train.sbatch full "$smoke_job"
```

The smoke uses a real training batch and synchronizes CUDA after the optimizer step. Its success marker is written after validation of the optimizer update. Full jobs require that marker and compare code/data fingerprints and image metadata against the smoke run. Both modes bind the pilot read-only and create a fresh job directory. GPU and driver details appear in `cabinet-open-qc-<id>.log`. PyTorch, CUDA build, cuDNN, GPU properties, and other library versions appear in `results/training_config.json`.

## Artifacts

Full runs write to `runs/qc-full-<id>/results/`. The directory contains `best.pt`, `last.pt`, the split/fingerprint manifest, configuration, training curves, metric JSON files, frame predictions, event matches, and plots. The confusion plots show the visible door-skill slice. Metrics on all three primary frame subsets and by episode are in `validation_metrics.json` and `test_metrics.json`. CUDA smoke artifacts are in `runs/qc-smoke-<id>/`. The earlier `cpu-smoke.FJfBKO` and `slurm-15668818` runs retain their original pre-QC provenance.

The pilot covers one task, one cabinet asset, and three test episodes. Compare RGB to the phase baseline on the visible door-skill slice and inspect transition timing and per-door failures before inferring that the CNN reads visual door state.
