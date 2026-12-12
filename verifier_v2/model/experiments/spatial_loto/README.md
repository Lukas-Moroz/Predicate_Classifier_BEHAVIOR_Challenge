# spatial_loto: LOTO trainer for spatial SigLIP features (PROTOCOL_V3 exp. 2) + the single M2 held-out evaluation

Rules: `../PROTOCOL_V3.md` (with the 2026-12-01 addendum). Choices written before any result: `DESIGN.md`. Code only; no real
spatial result exists yet. Everything is run inside the encoder SIF through `pyrun.sh` (CPU, scratch read-only, this dir rw).

| file | role |
|---|---|
| `DESIGN.md` | candidate list (50 configs), selection/tie-break, M2 rules |
| `splib.py` | loader (via `v3_joint/loto_v3.load_data`, pinned sha256), cell inputs, heads (linear/MLP/attention), fitter, choose() |
| `loto_spatial.py` | `run` (resumable) and `select` for one encoder |
| `compare.py` | per-predicate table: v3_joint winner vs spatial candidates vs elapsed-time baseline + "visually verified" rule; G-vs-A sanity |
| `final_m2.py`, `final_m2.sh` | `select` the single model over v3_joint + both encoders; `final` = the ONE held-out evaluation (STARTED guard) |
| `run_all.sh` | wait for DONE.json x3, run + select + compare for one encoder |
| `smoke.sh`, `smoke_test.py` | plumbing proof on `*_sub40` dirs (numbers meaningless) |

## Commands (after the GPU extraction jobs finish; real feature dirs need DONE.json)
```
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto
bash run_all.sh base      # siglip-base-p16-384; waits for the three DONE.json (poll 60 s, WAIT_HOURS=24), then run/select/compare
bash run_all.sh so400m    # siglip-so400m-p14-384 (same)
# WORKERS=4 THREADS=3 by default (keep THREADS=3). Resumable: re-run the same command after any crash / 'Illegal instruction'
# (no-AVX2 node: rerun on another node). Subset: ONLY='^(G|GC|S2)_' bash run_all.sh base  (selection then refuses unless ALLOW_PARTIAL=1; partial is never usable for M2)
# Equivalent manual steps: bash pyrun.sh loto_spatial.py run --tag siglip-base-p16-384 --workers 4 --threads 3
#                          bash pyrun.sh loto_spatial.py select --tag siglip-base-p16-384
#                          bash pyrun.sh compare.py --tags siglip-base-p16-384 siglip-so400m-p14-384   (writes compare/compare*.md, never overwrites)
# When BOTH encoders are selected:
bash final_m2.sh select                          # safe: saved LOTO selections only -> final_m2/m2_selection.json
bash final_m2.sh final --i-confirm-m2 --threads 3   # ONE-TIME held-out evaluation. NOT run. Refused if final_m2/STARTED exists.
```
Outputs per encoder: `runs/<tag>/{oof_results.jsonl, oof_preds/, pred_index.parquet, selection.json, selection.md, logs/}`.
`run` refuses to start if `pred_index.parquet` differs from `v3_joint/pred_index.parquet` (sample_id, task, label, predicate, usable).

## Verified (CPU, `*_sub40` dirs, both encoders; log `logs/smoke_full_stdout.txt`, `logs/smoke_*.log`)
- Whole pipeline runs: load/align (three datasets), 50 configs x 11 folds (550 results per encoder, resumed run = 0 fits), select,
  compare, M2 select, M2 final (smoke path: `val` stands in for test_episode, all real `test_*` labels masked to -1).
- `fit_predict_sp` equals `loto_v3.fit_predict` bitwise for G and GC configs; `Cells.gather` equals `load_spatial.concat_inputs`;
  one AT/S/GC fit per family gives finite logits; AT fit is bitwise deterministic at 2 threads.
- Guards: second `final` in the same dir refused (STARTED); `final` without `--i-confirm-m2` refused; `select` refuses to change an existing choice.
- v3_joint path of `final_m2.py final` also exercised (smoke, forced candidate).
- NOT verified: anything on real features (dimension/memory at full size, runtime), G-vs-v3_joint-A agreement, 3-thread bitwise reproducibility on a real run.

## Compute estimate (from a synthetic 3-thread step benchmark; real runs may differ)
S4 MLP-256 (base) ~0.085 s/step, ~315 steps/epoch -> ~9 min per fold-fit; AT ~0.16 s/step (~17 min/fold); so400m ~1.4x. Roughly 35 worker-hours
per encoder with the G/GC full grid included, i.e. ~9 h wall on 4 workers x 3 threads if the node is not contended (12 cores are shared).
Memory: pooled inputs ~1 GB per worker; cells are streamed from the fp16 memmaps (page cache shared across workers).
