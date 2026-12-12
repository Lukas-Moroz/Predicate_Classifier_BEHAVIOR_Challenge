# experiments/spatial — spatial SigLIP features (PROTOCOL_V3 experiment 2)

**Why.** Frozen SigLIP's single pooled embedding recognises OPEN in familiar tasks (.975) but on unseen tasks does
no better than elapsed time (`../v2_loto/RESULTS.md`). Hypothesis (not yet tested): the spatial detail (where the
door edge or the object is) is lost in pooling. This folder only **extracts** features; LOTO training/selection
under `../PROTOCOL_V3.md` is done by a separate agent.

Submission: `SUBMIT.md`. CPU verification: `CPU_VERIFY.log`. Files:

| file | role |
|---|---|
| `extract_spatial.py` | chunked, resumable extraction (reuses `model/extract_features.py` + `model/common.py` unchanged by import) |
| `spatial_smoke.py` | device smoke: parity, grids, memory probe at the job batch, head determinism |
| `spatial_pipeline.sh` / `spatial.sbatch` / `submit_all.sh` | job wrapper (modeled on `model/run_pipeline.sh` / `train.sbatch`), one job per (encoder, dataset) |
| `load_spatial.py` | reader for the trainer (`load_spatial`, `align_to`, `concat_inputs`) |
| `cpu_verify.sh`, `CPU_VERIFY.log` | end-to-end CPU verification |
| `encoders/` | so400m download, load check, `so400m/ENCODER.json`, `env_so400m.sh` |
| `hf_cache/` | pinned google/siglip-so400m-patch14-384 snapshot (offline) |

## Encoders

| arg | model | revision | D (pooled) = Dv (tokens) | patch grid | ENCODER.json |
|---|---|---|---|---|---|
| `base` | google/siglip-base-patch16-384 (as v1/v2) | 41aec1c83b32e0a6fca20ad88ba058aa5b5ea394 | 768 | 24×24 | `verifier_v2/encoder/ENCODER.json` |
| `so400m` | google/siglip-so400m-patch14-384 | 9fdffc58afc957d1a03a25b10dba0329ab15c2a3 | 1152 | 27×27 | `encoders/so400m/ENCODER.json` |

Both: same SIF (`og/behavior.sif`) and overlay (transformers 4.53.2, …) as `encoder/env.sh`, fp32, eager attention,
offline. The so400m processor/tokenizer files are byte-identical to base (same sha256: 384×384 bicubic squash,
mean/std 0.5; same 32k sentencepiece). `common.load_encoder` re-verifies every file sha256 before loading.

## Feature dir format (`features/<encoder-tag>_<samples-sha16>[selection]/`)

`<encoder-tag>` ∈ {`siglip-base-p16-384`, `siglip-so400m-p14-384`}; `<samples-sha16>` = first 16 hex of the
samples.parquet sha256 (open_hard `9fef69e4b599e892`, inside_v2 `c35f132610185082`, toggled_v1 `6ef453ca33781003`);
selection suffixes (`_sub40`, `_stride2`, `_cap…`, `_fp16`) as in `model/extract_features.feature_tag`.

**Use a dir only if `DONE.json` exists.** Rows are in samples.parquet order (after selection), identical to the
v1/v2 `model/features/<sha16>/features.pt` row order for the same samples (same `select`).

| file | dtype / shape | content |
|---|---|---|
| `features.pt` | torch dict | same keys as v1/v2 `features.pt`: `sample_id`, `label`, `split`, `img_emb` (N,D) fp32 = pooled embedding (**the v1/v2 image feature**), `txt_emb` (Q,D), `query_texts`, `query_index` (N), `counterpart_texts`/`counterpart_emb` (v1 definition), `logit_scale_exp`, `logit_bias`, `encoder`, `definition`, `runtime`, … **plus** `predicate`, `task_id` (N), `counterpart_ext_texts`/`counterpart_ext_emb`, `grids`, `patch_grid` |
| `global.npy` | float32 (N, D) | pooled embedding (same values as `features.pt:img_emb`; the resumable working copy) |
| `grid2x2.npy` | float16 (N, 4, Dv) | last-layer patch tokens average-pooled to 2×2 cells |
| `grid4x4.npy` | float16 (N, 16, Dv) | same, 4×4 cells |
| `manifest.json`, `chunks/chunk_NNNN.json` | json | definition; per-chunk completion markers (sample-id sha + content sha) |
| `features.json`, `DONE.json` | json | metadata; sha256 of every file |

Definitions:
- **Pooled (`img_emb`, `global`)**: `vision_model(...).pooler_output` = `SiglipModel.get_image_features`
  (attention-pooling head; in the text space; not normalised). Same definition as v1/v2 (smoke checks parity).
- **Grid cells**: `vision_model(...).last_hidden_state` (post-layernorm patch tokens, i.e. what the pooling head
  attends over; vision hidden space, **not** the text space, not normalised) reshaped row-major to n×n
  (n = 24 base, 27 so400m), `F.adaptive_avg_pool2d` to g×g. Cell index = `row * g + col`, row 0 = **top** of the
  crop, col 0 = **left**. The crop is squashed to 384×384 by the processor (aspect not kept). For base, 24 is
  divisible by 2 and 4, so cells are disjoint 12×12 / 6×6 patch blocks. For so400m (27) adaptive bins overlap by
  one patch row/col (e.g. 4×4 bins [0,7),[6,14),[13,21),[20,27)).
- **Counterparts (zero-shot)**: `counterpart_*` is `common.counterpart_query` (open → "… is closed"; None/NaN for
  inside and toggled_on), so `model/train.zero_shot(feat)` gives exactly the v1/v2 baseline. `counterpart_ext_*` is
  **new and not used by v1/v2**: open → "is closed", inside "X is inside Y" → "X is not inside Y", toggled_on
  "X is turned on" → "X is turned off". Use it only if the trainer's protocol says so; report which one was used.
- fp16 grids: storage only. CPU-verify max relative cast error and absmax are in `smoke/smoke_passed.json`.

## Reading it (LOTO trainer)

```python
import sys; sys.path.insert(0, ".../experiments/spatial"); sys.path.insert(0, ".../verifier_v2/model")
from load_spatial import load_spatial, align_to, concat_inputs
feat = load_spatial(".../features/siglip-base-p16-384_9fef69e4b599e892")   # verify=True also checks sha256s
rows = align_to(feat, pool_df)                       # pool_df: samples rows (e.g. v2_loto pool), by sample_id
X = concat_inputs(feat, rows, grid="grid2x2")       # (n, D + 4*Dv) = [global, grid-flattened], L2-normalised parts
cells = feat["grid4x4"][np.sort(rows)]              # memmap; read sorted, cast to float32
from train import zero_shot; pair, sig = zero_shot(feat)   # v1/v2 zero-shot baseline (pair NaN unless OPEN)
```

Heads named in PROTOCOL_V3 exp. 2 (to be implemented by the trainer, same grid as v2/v3_joint):
- **linear / MLP on `[global, grid-flattened]`**: base 768 + 4·768 = 3,840 (2×2) or 768 + 16·768 = 13,056 (4×4);
  so400m 5,760 / 19,584. (v1-style query inputs `[i, t, i⊙t]` apply to the global part only — the cells are in a
  different space than the text.)
- **1-layer attention over cells**: tokens = [proj(global), proj(cell_1..cell_k)] + learned position embedding;
  one learned query, one `nn.MultiheadAttention` layer, linear out. `spatial_smoke.AttnCells` is a reference
  implementation used only to check CUDA determinism of its backward (not a tuned model).

## Storage (estimated from the formats above; actual sizes in `DONE.json`/`du`)

| | bytes/row | open_hard 94,753 | inside_v2 56,765 | toggled_v1 9,905 | total 161,423 |
|---|---|---|---|---|---|
| base (global fp32 + 20 cells fp16 × 768) | 33,792 | 3.2 GB | 1.9 GB | 0.33 GB | **5.5 GB** (+0.5 GB img_emb copy in features.pt) |
| so400m (× 1152) | 50,688 | 4.8 GB | 2.9 GB | 0.50 GB | **8.2 GB** (+0.7 GB) |

No per-chunk copies are kept (the memmaps are the only copy), so the total is ~15 GB for all six dirs.
Full 24×24 / 27×27 token maps were **not** stored (base 576×768×2 B = 885 KB/row → 143 GB total).
