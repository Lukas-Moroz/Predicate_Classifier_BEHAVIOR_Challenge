# strict_threshold RESULTS (sensitivity reanalysis of existing OOF outputs; see NOTE.md). 2026-12-01

Pooled = published rule (one threshold per predicate chosen on ALL folds' OOF logits, test task included).
Strict = threshold for left-out task T chosen on the other tasks only (same best_threshold rule); elapsed-time
baseline re-scored the same way. Verdict rule unchanged: gap >= 0.05 and ahead in >= ceil(0.8 x folds).
Sanity: pooled numbers reproduce the published selection values exactly. Code: strict.py, ft_strict.py; data:
results.json, results_finetune.json. No held-out rows (asserted).

## LOTO (open_hard / inside_v2 / toggled_v1 pool), mean fold bal. acc  pooled -> strict
| model | predicate | model | elapsed | gap | folds ahead (need) | verified | mean fold AUROC |
|---|---|---|---|---|---|---|---|
| v3_joint A_mlp256 | open (5) | .713 -> .634 | .606 -> .601 | +.108 -> +.033 | 3 -> 2 (4) | no -> no | .820 |
| v3_joint | inside (6) | .687 -> .681 | .724 -> .685 | -.038 -> -.004 | 4 -> 4 (5) | no -> no | .672 |
| v3_joint | toggled_on (3) | .661 -> .509 | .768 -> .651 | -.107 -> -.142 | 1 -> 0 (3) | no -> no | .807 |
| spatial base S4 | open | .711 -> .638 | .606 -> .601 | +.105 -> +.037 | 4 -> 3 (4) | YES -> no | .855 |
| spatial base S4 | inside | .697 -> .689 | | -.027 -> +.004 | 4 -> 4 (5) | no -> no | .714 |
| spatial base S4 | toggled_on | .640 -> .501 | | -.128 -> -.149 | 1 -> 0 (3) | no -> no | .786 |
| **so400m GC (M2 selection)** | **open** | **.745 -> .679** | .606 -> .601 | **+.139 -> +.079** | **4 -> 3 (4)** | **YES -> no** | .886 |
| so400m GC | inside | .700 -> .698 | | -.024 -> +.013 | 4 -> 4 (5) | no -> no | .774 |
| so400m GC | toggled_on | .736 -> .552 | | -.032 -> -.099 | 1 -> 1 (3) | no -> no | .856 |

OPEN per fold (model / elapsed), so400m strict: task 2 .537/.577 (pooled .839), 8 .718/.612, 25 .847/.585,
67 .537/.685, 70 .759/.544. The verdict flips because task 2 collapses when its threshold comes from the other
tasks (the same threshold-transfer failure as grounding/loto_detector); task 67 is behind elapsed under both rules.

## Finetune (open_v2 every-4th-frame subset, 4 task-grouped folds), mean task bal. acc  pooled -> strict
| model | pooled | strict |
|---|---|---|
| fine-tune last4 lr1e-5 ep1 (selected) | .909 | .905 |
| b2 frozen v3 winner | .871 | .869 |
| b1 | .853 | .851 |
| elapsed time | .564 | .559 |
Strict ft - b2: +.035, 22/24 tasks ahead, bootstrap 95% CI [.022, .051] -> the fine-tune conclusion is robust
to the threshold rule (folds hold 6 diverse tasks each, so other-fold thresholds transfer).

## Verified vs interpretation
- Verified: under strict thresholds NO predicate of any LOTO model is "visually verified"; the so400m OPEN gap
  stays >= 0.05 (+.079) but it is ahead in 3/5 folds (needs 4). AUROC (threshold-free) is unchanged by this.
- Interpretation: the pooled-threshold "YES" for OPEN rests on task 2's threshold being tuned with task 2's own
  scores. Ranking quality improved (AUROC .820 -> .886) but per-task calibration did not. Config selection was not
  redone under the strict rule (limitation).
