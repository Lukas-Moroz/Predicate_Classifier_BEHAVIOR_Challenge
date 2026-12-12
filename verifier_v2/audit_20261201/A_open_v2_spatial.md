# Audit A: open_v2 LOTO + spatial LOTO (2026-12-01 ~19:40 UTC, read-only, Claude)
Paths are relative to `verifier_v2/model/experiments/`. Nothing in the project was edited or rerun. The only computation was a read-only re-threshold of saved OOF logits (script below).

## 1. open_v2_loto: FAILED, never completed (0/24 folds, no results anywhere)
VERIFIED
- 15705515: started 06:40 on cn-06-13-09 with `workers=4 threads/worker=3` (`logs/slurm-open-v2-loto-15705515.log:5`). It died 48 s after the data loaded with `BrokenProcessPool` (:17) and `Detected 2 oom_kill events` (:18). Its mem limit is not in the log.
- 15706117: 64G, 12 CPUs, WORKERS=4 (`../../../submit_overnight2.sh:10`). It started 07:43 on cn-15-11-02 (`logs/slurm-open-v2-loto-15706117.log:1,5`) and died the same way 34 s after loading (:17, :18 `1 oom_kill event`).
- No later job left a trace. `logs/` holds only these 2 slurm logs + 2 runtime JSONs (newest 07:44). `oof_preds/` is empty, `oof_results.jsonl` is 0 bytes, and there is no `selection.md`. 15698970 (the original afterok job in RESUME) has no log, so it never ran. No MaxRSS is printed in the logs; sacct is not available on this node.
- Data as logged: 24 folds, 248,011 usable pool rows, held-out tasks [11, 82, 83, 86] excluded (:2-4). `final`/`tracker` are refused by the wrapper (DESIGN.md "Implementation"). Held-out tasks were NOT evaluated.
- Pre-registered rule (DESIGN.md "Folds and metric"): mean of 24 fold BAs at one pooled-OOF threshold, gap to elapsed time >= 0.05 AND ahead in >= 20/24 folds. This is 7 fits x 24 folds (14 config ids). The design memory estimate was 7.2 GB/worker; 8 workers would need ~75 GB.
INTERPRETATION
- Both OOMs happened within the first fits. 64G/4 workers was not enough, so each worker needs more than ~16 GB (agrees with QUEUE NOTE, RESUME.md:188). The design's 7.2 GB/worker is an underestimate.
- Runtime estimate: ~40 worker-hours (DESIGN). With 3 workers that is ~13-15 h wall, which is tight for the Dec 3 presentation.
- Caveat for when it runs: DESIGN uses the pooled-OOF threshold, which includes the test task. Per the CALIBRATION note, also report BA with the threshold chosen on the other 23 tasks.
NEXT ACTION (owner, from a KOA login shell; the job resumes on rerun)
```
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_loto
sbatch --cpus-per-task=9 --mem=120G --time=1-00:00:00 --export=ALL,WORKERS=3 loto_cpu.sbatch
# if it OOMs again: --cpus-per-task=6 --mem=120G --export=ALL,WORKERS=2.  Afterwards: sacct -j <id> -o JobID,State,MaxRSS,Elapsed
```

## 2. spatial_loto: BOTH ENCODERS COMPLETED; compare.py CRASHED (no compare/ output)
VERIFIED
- base: job 15700881, cn-15-11-01, 06:48-08:17. 550/550 (config x fold) results, `failed.jsonl` is empty, 550 oof_preds files. Selected `S4_mlp256_do0.5_wd0.01_ep20` (`logs/slurm-spatial-loto-15700881.log:6,557`).
- so400m: job **15705516** (not 15698387), vn-08-05-01, 07:21-10:09. 550/550 results, no failures. Selected `GC_mlp64_do0.5_wd0.01_ep20` (`logs/slurm-spatial-loto-15705516.log:557`).
- 15698386 and 15698387 have no logs, so they never ran (they were probably replaced). `logs/run_siglip-base-p16-384_20261201T004749.log` is an earlier attempt that exited at 00:47 because DONE.json was missing.
- Both runs then crashed in `compare.py` (logs :593-599): `compare.py:79 abs(e - el0[p])` raises `TypeError: float - dict`. `el0[p]` is the elapsed dict; it should be `el0[p]["mean_fold_bacc"]`. As a result `compare/` does not exist, and `final_m2/` (select) does not exist either. Only smoke dirs are present.
- Held-out: the logs show `heldout_tasks=[11, 85, 89]` and folds [0,2,8,25,50,54,62,67,70,77,91] (the v3 datasets' held-out set). No held-out evaluation was run.
- Published numbers (selection.json, pooled-OOF threshold INCLUDING the test task). Both selected models are marked `visually_verified=true` for OPEN only: base 0.711 vs elapsed 0.606, 4/5 folds; so400m 0.745, 4/5. INSIDE and TOGGLED_ON are false for both.

Re-threshold audit (my script; it reproduces the published pooled_incl values exactly, e.g. v3 OPEN 0.713, and the calibration study's v3 OPEN 0.646 and TOGGLED 0.545). The elapsed baseline is the published per-fold value; its threshold was not re-derived.
excl-pooled = threshold maximising pooled BA on the other tasks; excl-macro = threshold maximising mean per-task BA on the other tasks (calibration PROTOCOL rule).

| model (selected) | pred | elapsed | pooled incl (ahead) | excl-pooled (ahead) | excl-macro (ahead) | passes rule? |
|---|---|---|---|---|---|---|
| v3_joint A_mlp256 | open | 0.606 | 0.713 (3/5) | 0.636 (2/5) | 0.646 (2/5) | no |
| base S4_mlp256 | open | 0.606 | 0.711 (4/5) | 0.637 (3/5) | 0.618 (2/5) | only incl |
| so400m GC_mlp64 | open | 0.606 | 0.745 (4/5) | 0.680 (3/5) | 0.683 (3/5) | only incl |
| base S4_mlp256 | inside | 0.724 | 0.697 (4/6) | 0.689 (4/6) | 0.694 (4/6) | no |
| so400m GC_mlp64 | inside | 0.724 | 0.701 (4/6) | 0.698 (4/6) | 0.694 (4/6) | no |
| base S4_mlp256 | toggled_on | 0.768 | 0.640 (1/3) | 0.501 (0/3) | 0.501 (0/3) | no |
| so400m GC_mlp64 | toggled_on | 0.768 | 0.735 (1/3) | 0.552 (0/3) | 0.702 (1/3) | no |

- so400m OPEN per fold (excl-pooled): task 2 0.537 (elapsed 0.577), 8 0.718, 25 0.847, 67 0.537 (elapsed 0.685), 70 0.760. Task 2 drops from 0.839 to 0.537 once its own frames no longer set the threshold.
- Exploratory family-best rows (not pre-specified, selection effect): so400m `G_mlp64_do0.5_wd0.0001` OPEN excl-pooled 0.712 (4/5) and `ATC_attn` OPEN 0.717 (4/5) pass under excl-pooled but not under excl-macro (0.656 and 0.639, 2-3/5). so400m G TOGGLED_ON reaches 0.747-0.780 but is 2/3 ahead and below elapsed.
INTERPRETATION
- Spatial base is no better than v3_joint (the input-G sanity row matches v3 A: 0.710 vs 0.713 OPEN). so400m is the only gain: about +0.04 OPEN BA and higher AUROC (0.839 vs 0.785 macro).
- With honest thresholds, NO predicate is visually verified for any selected model. so400m OPEN beats elapsed by +0.07 but leads in only 3/5 folds; tasks 2 and 67 fail. Threshold transfer, not ranking, is again the failure mode (consistent with CALIBRATION).
- Elapsed-time baseline thresholds probably include the test task as well. If so, the comparison is uneven in the baseline's favour; re-derive them before final claims.
NEXT ACTIONS
1. Owner/Codex: fix `compare.py:79` (use `el0[p]["mean_fold_bacc"]`), then `bash pyrun.sh compare.py --tags siglip-base-p16-384 siglip-so400m-p14-384`. CPU, seconds, never overwrites.
2. Add the test-task-excluded threshold columns (or adopt the CALIBRATION rule) to compare/final_m2 before `final_m2.sh select`. Do not run `final --i-confirm-m2` until open_v2 finishes and the review is done (M2 is one-shot).
3. Optional pre-registration: start-offset calibration (CALIBRATION winner) applied to so400m GC OOF logits.

Audit script (read-only, ran in encoder SIF, writes only to scratch): /tmp/claude-0/-mnt-lustre-koa-scratch-lmoroz-BEHAVIOR-1K-lukas-testing-predicate-classifier/c2341c33-afc3-494b-965b-4c5f926d8285/scratchpad/spatial/nested_thr.py (output nested.json, table.txt in the same dir; scratch may be cleared).
