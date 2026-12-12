# spatial_loto: LOTO selection with spatial SigLIP features (PROTOCOL_V3 experiment 2) -- DESIGN

Written 2026-12-01, BEFORE any spatial result exists (no real spatial feature dir was used; only the `*_sub40` plumbing dirs
will be touched, by `smoke.sh`). Binding, unchanged: `../PROTOCOL_V3.md` (incl. the 2026-12-01 addendum),
`../v2_loto/PROTOCOL.md`, `../v3_joint/DESIGN.md` (data rules). This file only records implementation choices.
The candidate list below is complete and fixed now; nothing is added after a result is seen.

## Data and folds (identical to v3_joint)
- Same three datasets/tables as v3_joint (open_hard `9fef69e4b599e892`, inside_v2 `c35f132610185082`, toggled_v1
  `6ef453ca33781003`), read through `v3_joint/loto_v3.load_data` (imported, not edited; flags normalised, INSIDE
  boundary_uncertain relabel, `usable` = label>=0 & no near_occluder & no not_visible, pool = train/val of non-held-out
  tasks, held-out tasks 11/85/89 excluded, t_norm, role, truth_sim). The spatial `features.pt` has the same keys as v1/v2
  (checked: the table sha256 must equal `data_sha256`), so the same code path is used.
- Folds: leave one task_id out over the union of pool tasks (11 folds; OPEN 5, INSIDE 6, TOGGLED 3 per predicate).
- The pooled part of every input is `train.build_inputs(feat)` = `[i, t, i*t]` (L2-normalised parts) from the spatial
  dir's `img_emb` (= v1/v2 pooled embedding). Query/text inputs apply ONLY to the pooled part.
- Cell inputs: `grid2x2` / `grid4x4` cells, each cell L2-normalised (as `load_spatial.concat_inputs`), flattened in
  cell order. Cells are read from the float16 memmaps batch-wise and cast to float32 (no copy of the grid in RAM).
- A consistency check in `run`: the spatial pool/pred index (sample_id, task_id, label, predicate, usable) must equal
  `v3_joint/pred_index.parquet`; otherwise refuse.

## Candidate inputs (complete list)
| name | input to the head |
|---|---|
| G | pooled `[i, t, i*t]` only (= v3_joint input A) |
| GC | G + 2 scalars: zero-shot logits `s_pos` (query text) and `s_neg` (`counterpart_ext_*` text), `logit_scale_exp*cos + logit_bias`, as v3_joint's C but with the ext texts |
| S2 / S2C | `[pooled(+C scalars), 2x2 cells flattened]` |
| S4 / S4C | `[pooled(+C scalars), 4x4 cells flattened]` |
| AT / ATC | 1-layer attention over the 4x4 cells plus the pooled vector as an extra token (C scalars appended to the pooled vector for ATC) |
Counterpart texts (defined before any result that uses them, README of `../spatial`): open "... is closed", inside "... is not inside ...",
toggled_on "... is turned off".

## Heads and grid (complete list: 50 configs)
- **G and GC: the full v3_joint grid** (linear: wd {1e-4,1e-2} x ep {5,20}; MLP hidden {64,256} x dropout {0.2,0.5} x wd {1e-4,1e-2} x ep {5,20}) =
  20 + 20 configs. ep5 is read off the ep20 fit (snapshot at epoch 5), exactly as v3_joint (verified there bitwise at 3 threads).
- **S2, S2C, S4, S4C: two configs each**: `linear_wd0.01_ep20` and `mlp256_do0.5_wd0.01_ep20` (= v3_joint's winner head) = 8 configs.
- **AT, ATC: one config each**: `attn_do0.5_wd0.01_ep20` = 2 configs. Architecture (fixed, not tuned): d=256, 4 heads;
  `Linear(pooled->d)` for the pooled token, `Linear(Dv->d)` for each of the 16 cells, + learned position embedding (17 x d),
  LayerNorm, ONE learned query, one `nn.MultiheadAttention` (batch_first, no attention dropout), Dropout(0.5) on the attended
  vector, `Linear(d->1)`.
- Training exactly as v3_joint: AdamW lr 1e-3, batch 256, class-weighted BCE (pos_weight = n_neg/n_pos of the training rows),
  seed 0 (torch.manual_seed + generator for the permutation), fixed epochs, no early stopping, `set_determinism("strict")`,
  **3 torch threads** per worker (v3_joint found 6 threads differ numerically). For G/GC the code path is
  `loto_v3.fit_predict` itself (bitwise identical; the smoke test asserts that our general fitter reproduces it for a G config).
- Config ids: `G_linear_wd0.0001_ep5`, `GC_mlp256_do0.5_wd0.01_ep20`, `S4_linear_wd0.01_ep20`, `AT_attn_do0.5_wd0.01_ep20`, ... (v3_joint input `A` = our `G`).

## Selection rule (the v3_joint rule, unchanged)
Per predicate: one threshold = argmax balanced accuracy on that predicate's pooled OOF logits; Score(P) = mean over P's folds of
balanced accuracy at that threshold; primary metric = macro mean over predicates of Score(P); tie-break within 0.005: macro mean
fold AUROC (within 0.005), then simplicity. Simplicity order (extension needed because heads/inputs are new; written now):
`(input_rank, head_rank, epochs, source_rank)` with input_rank G/A=0 < GC=1 < S2=2 < S2C=3 < S4=4 < S4C=5 < AT=6 < ATC=7,
head_rank linear 0 < mlp64 1 < mlp256 2 < attn 3, source_rank v3_joint 0 < base 1 < so400m 2. Same sensitivity reports as v3_joint
(exact-AUROC reading, single shared threshold), never used for the choice.
- `loto_spatial.py select` ranks the 50 configs of one encoder and writes that encoder's `selection.json`.
- The cross-candidate choice for M2 (v3_joint's 20 A configs + the 50 configs of each encoder) is made ONLY by `final_m2.py select`
  by the same rule on the union, from the saved LOTO results. It never touches held-out data.

## Baselines and "visually verified"
Same baselines, same folds and rows, computed with `loto_v3.loto_baselines` (majority, normalised elapsed time, zero-shot
pair [OPEN] / sigmoid, phase lookup). Additional informational baseline `zeroshot_pair_ext` (softmax over query vs ext counterpart; for
OPEN it equals the pair baseline). Rule (PROTOCOL_V3): Score(P) - elapsed Score(P) >= 0.05 and ahead in >= ceil(0.8*n_folds) folds
(`loto_v3.visually_verified`). `compare.py` prints it for v3_joint's winner and for the best config of each candidate family per
encoder. Only the single selected model's verdict is a pre-specified claim; the others are exploratory (several candidates
looked at per predicate = a selection effect), and the table says so.

## Held-out (M2) evaluation (addendum: M1 merged into M2)
`final_m2.py final` evaluates ONCE the single model chosen by `final_m2.py select`: refit on the whole pool (pool & usable, all
predicates), per-predicate pooled-OOF thresholds from the chosen run's `selection.json`, slices/metrics/bootstrap as
`loto_v3.cmd_final` (copied), baselines as there. A `final_m2/STARTED` file is written before anything held-out is read, and a rerun
is refused. Held-out sets already seen before M2: OPEN task 11 (twice: v1, v2), OPEN test_episode (v1, v2); INSIDE 85 and TOGGLED_ON 89 and their test_episode: never.
The smoke path of `final_m2.py` never reads held-out labels: the tiny `val` split plays "test_episode", real test splits are masked.

## Resumability and layout
One JSON line per (config, fold) in `runs/<tag>/oof_results.jsonl` + `oof_preds/<config>__task<id>.npy` (all train/val rows of the
left-out task, as v3_joint). Re-running resumes; existing results are never overwritten or deleted. `runs/<tag>` is the real run;
`runs_smoke/<tag>_sub40` is plumbing only.
## Compute note
Per-fold cost is dominated by S4/S4C MLP-256 (~15k inputs) and AT. Jobs are submitted most-expensive first.
`--only <regex>` restricts configs (e.g. run G/GC/S2/AT first); selection requires all 50 unless `--allow-partial` is given (then it is flagged and not usable for M2).
