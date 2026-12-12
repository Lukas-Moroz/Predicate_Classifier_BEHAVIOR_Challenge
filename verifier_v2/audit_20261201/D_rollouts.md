# D. Overnight rollouts + scoring chain oracle_v2: audit (2026-12-01, read-only, EXPLORATORY)

Paths are relative to `verifier_v2/`. "pos" = visible frames scored with simulator truth = 1. No jobs were submitted and no files changed except this report. Scratch: the per-episode inventory script and the calibration re-check are in `/tmp/claude-0/-mnt-lustre-koa-scratch-lmoroz-BEHAVIOR-1K-lukas-testing-predicate-classifier/c2341c33-afc3-494b-965b-4c5f926d8285/scratchpad/rollout/` (`inv.py`, `inv.tsv`, `calcheck_v2.py`, `calcheck_oracle_v2_v3joint_thrv2.csv`).

## 1. Run inventory (VERIFIED: `rollout/runs/*/logs/runner.log`, `json/*.json`, `shadow/*/DONE`, `steps.jsonl`)
| run (job) | requested ids | DONE / req | success | q>0 eps | positive frames (atom-frame rows) | failures |
|---|---|---|---|---|---|---|
| radio sel1 (15697214) | 308 306 310 305 | 4/4 | 3 (306,308,310) | - | 3 | none |
| radio sel2 (15697215) | 308 306 310 305 | 4/4 | 2 (306,308) | - | 2 | none |
| radio sel3 (15698439) | 301-304,307,309 | 6/6 | 1 (301) | - | 1 | none |
| radio sel4 (15705585, submit_more) | 311-320 | **4/10** (311,312,315,316) | 0 | - | 0 | 313, 314: 2 tries each, vulkan_gpu_crash/no_first_step (runner.log:12-21); 317 no_render_device -> FATAL (runner.log:31-32); 318-320 never tried |
| radio sel5 (15706404, night) | 301-310 | **4/10** (301-304) | 1 (303) | - | 1 | 305 no_render_device -> FATAL (runner.log:20-21); 306-310 never tried |
| radio sel6 (15706405, night) | 311-320 | **0/10** | - | - | 0 | FATAL no_render_device on first episode (runner.log:6-7) |
| trash sel1 (15697213) | 309 308 301 304 | 4/4 | 0 | 301 (0.67), 308 (0.33) | 982 | none |
| trash sel2 (15701985 + duplicate 15702226) | 302 303 305 306 307 | 4/5 (303 missing) | 0 | 306 (0.33) | 33 | 14 vulkan crashes; **two jobs wrote to the same directory** (runner.log:1-8) |
| trash sel3 (15705586, more) | 310-315 | **3/6** (310-312) | 0 | 310 (0.67), 312 (0.33) | 3,520 | 313 no_render_device -> FATAL (runner.log:17-18); 314-315 never tried |
| trash sel4 (15705587, more) | 316-320 | **3/5** (316-318) | 0 | - | 0 | 319 no_render_device -> FATAL (runner.log:17-18); 320 never tried |
| trash sel5-sel8 (15706410-13, night) | 301-320 | 20/20 | **1** (sel6 309, q=1.0, ended at step 6002) | sel6 306, 310; sel7 314; sel8 317 (0.67), 318 | 2,619 (sel6) + 1,444 (sel7) + 3,293 (sel8) | none |
| fridge pilot (15693029) | 301 | 1/1 | 0 | - | 0 | none |

Totals: radio 22/44 episodes done, 7 successes, **7 positive frames** (runs end at success, so each success has exactly one positive frame). Trash 34/40 done, **1 full success**, 11 episodes with at least one inside atom true, **11,891 positive atom-frame rows** (table labels), of which 11,066 are visible and scored. Fridge: 0 positives.
- Five jobs died within the same 20-second window, 09:07:07-09:07:25, on three nodes (gn-16-26, -30, -18), all with `no_render_device`. Four vulkan crashes also happened together at 08:11 on two nodes. Trash sel5-8 then started at 09:07:58 **on the same two nodes** (gn-16-26/30) and finished 20/20.
- trash sel2 data integrity: in `shadow/picking_up_trash_302_0` and `305_0`, `steps.jsonl` has 1,626 and 4,722 lines, while summary.json and json report 7,902 steps. The steps and frames come from the other job's crashed attempt, and DONE, summary and json come from the job that finished. The episode-level success and q values do not describe the frames that were logged. 302 adds 1,629 all-negative rows to the table; 305 has 0 visible frames.

## 2. Chain NAME=oracle_v2 status (VERIFIED from logs)
| stage | job | result | evidence |
|---|---|---|---|
| table | 15706473 | OK, 57 episodes, 296,394 rows | `rollout_eval/logs/slurm-roll-table-15706473.log:2-60` |
| oracle extract | 15706474 | OK, 127,883 visible rows, features `fa0407dc184cf8ff_vis` | `slurm-roll-extract-15706474.log:3,167-169` |
| detect | 15706475 | **FAILED: TIME LIMIT** (6 h) after chunk 166 of 224; 170 chunk files kept (resumable) | `slurm-roll-detect-15706475.log:169`; `detections/oracle_v2/chunks` |
| detector extract / score+det | 15706476 / 15706478 | never ran: no log and no `tables/detector_v2` (probably stuck pending with DependencyNeverSatisfied, not checked) | `rollout_eval/logs/` listing |
| score (oracle) | 15706477 | OK, but "detector scoring skipped" | `slurm-roll-score-15706477.log:577-579` |
- The table now includes all finished episodes: 57 = 34 trash + 22 radio + 1 fridge, which matches the DONE count in section 1 exactly; partial attempts were skipped (table log:59). **Why oracle_v1 had only 1 of 4 trash episodes:** `tables/oracle_v1` was written at 01:17, while trash sel1 was still running. Only 309 had finished, at 00:55; 308, 301 and 304 finished at 01:35, 02:14 and 02:53. Radio sel2 305 (01:29) was missed for the same reason. This was a timing problem, not a code bug.
- Report quirk: the "episodes" column in the pooled and per-run tables counts unique episode names (`report_v3.py:26`, `g.episode.nunique()`), so repeated instances collapse: trash 19 vs 30 episodes with visible frames, radio 14 vs 22. Episodes with 0 visible frames (trash sel2 305, sel6 307, sel7 311, sel8 319) have no scored frames.

## 3. Key numbers, oracle crops, threshold rule v2 (VERIFIED: `SCORES_V3_oracle_v2.md:9-53`)
| task / predicate | oracle_v1 | oracle_v2 |
|---|---|---|
| radio toggled_on | AUROC 0.565, TPR 0.800, FPR 0.632 (**pos=5**, 4,139 frames) | AUROC **0.512**, TPR 0.714, FPR 0.662 (**pos=7**, 17,028 frames) |
| trash inside | AUROC n/a, FPR 0.032 (**pos=0**, 6,239 frames, 1 episode) | AUROC **0.704**, TPR **0.112**, FPR 0.024 (**pos=11,066**, 109,908 frames) |
| fridge open / inside | FPR 0.159 / 0.000 (pos=0) | same: same single episode |
- Trash by run: AUROC ranges from 0.470 (sel1, pos=973) to 0.902 (sel2, pos=33), with sel3 0.859 (pos=2,704) and sel8 0.698 (pos=3,293). TPR is ≤0.254 in every run. One sel1 episode-atom has AUROC 0.352 (301 can_114, pos=664).
- Radio by run: AUROC 0.048 to 0.711 (pos=1-3 each). These are noise-level estimates.
- Latch 3:0.5 false completions on all-negative atom-episodes: radio 15/15, trash 13/86, fridge 1/3 (`SCORES_V3_oracle_v2.md:38-53`).
- **Detector vs oracle crops on oracle_v2: NOT AVAILABLE** (detector branch did not finish). The only comparison is still oracle_v1, radio with pos=5: FPR 0.632 -> 0.136, AUROC 0.565 -> 0.760.

## 4. Calibration (first-K reference)
VERIFIED: the chain does not apply it. `score_cpu.sbatch` and `report_v3.py` have no calibration step. The only rollout check, `model/experiments/calibration/rollout_check.py:8`, read oracle_v1. I re-applied the frozen pre-registered choice, unchanged (radio b_start_K3 thr 7.10; inside and open b_start_K20 thr 4.18 / 4.43), to the oracle_v2 per_frame logits, read-only. Output is in scratch.
| task / predicate | FPR v2 -> calibrated | TP v2 -> calibrated | AUROC raw -> calibrated |
|---|---|---|---|
| radio toggled_on (pos=7) | 0.662 -> 0.144 | 5/7 -> **0/7** | 0.512 -> 0.580 |
| trash inside (pos=11,066) | 0.024 -> **0.264** | 1,241 -> 4,116 (TPR 0.11 -> 0.37) | 0.704 -> **0.624** |
| fridge open (pos=0) | 0.159 -> 0.677 | - | - |
The same failure pattern as on oracle_v1 holds with more data: calibration collapses radio true positives and raises trash and fridge false alarms. Trash ranking also gets worse.

## 5. INTERPRETATION (not verified)
- The 09:07 and 08:11 crash clusters look like a shared transient GPU/driver or filesystem event, not bad nodes. The runner's advice to "resubmit excluding <node>" is probably wrong, because new jobs ran fine on the same nodes one minute later.
- Inside on trash ranks moderately (AUROC 0.70, 11k positives across 11 episodes) but is badly miscalibrated at the rule-v2 threshold (TPR 0.11). This matches the RESUME "calibration, not ranking" synthesis. It is the first rollout evidence with real inside positives, but positives cluster in a few episodes and atoms, so the effective n is about 11 episodes, not 11k frames.
- Radio is effectively unmeasured: 7 terminal frames.

## 6. Caveats
Tiny effective n (radio 7 positives; trash 11 positive episodes; fridge 0). Thresholds come from the pool (rule v2) and must not be tuned on these rollouts. The trash sel2 302 and 305 entries are hybrids (section 1). Visibility is geometric only. Nothing here is "visually verified".

## 7. Next actions (exact; the user submits)
1. Resume detection, which skips finished chunks; 54 chunks remain, about 2 h at 127 s each: `cd rollout_eval && sbatch --partition=gpu,kill-shared --time=04:00:00 --export=ALL,TABLE=$PWD/tables/oracle_v2 detect.sbatch`. Then run `sbatch --dependency=afterok:<id> extract.sbatch tables/detector_v2/samples.parquet`. First `scancel` the stale 15706476 and 15706478 if they are still pending.
2. Then `sbatch --dependency=afterok:<detx> score_cpu.sbatch oracle_v2`. Note: this **overwrites** `SCORES_V3_oracle_v2.md` (`report_v3.py:82`, no exists check). Copy the current file aside first, or ask for a NAME-suffixed --out.
3. Optional reruns for missing episodes: radio 305-310 and 313-320 (sel5/sel6 never ran), trash 313-315 and 319-320. Do not add --exclude for these nodes.
4. Mark trash sel2 302 and 305 as hybrid, or exclude them, in any headline count.
5. Fix the report's "episodes" column (count (run, episode) pairs) before quoting it.
6. Calibration needs a new pre-registered visibility-aware anchor (RESUME CALIBRATION) before any further rollout use. Do not tune on these rollouts.
