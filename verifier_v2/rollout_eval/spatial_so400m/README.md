# spatial_so400m: score the rollouts with the M2-selected model (EXPLORATORY)

Written 2026-12-01 before any rollout number from this model exists.

Model: `siglip-so400m-p14-384 : GC_mlp64_do0.5_wd0.01_ep20` (spatial_loto/final_m2/m2_selection.json).
GC input = v3_joint input A on the so400m pooled embedding, `[i, t, i*t]` (train.build_inputs; i = SiglipModel.get_image_features
= vision pooler_output, t = query text embedding, both L2-normalised) + 2 zero-shot scalars
`s_pos = scale*cos(i, t) + bias`, `s_neg = scale*cos(i, counterpart_ext(query))  + bias` (spatial_loto/splib.load_all).
No grid cells are needed, so the rollout extraction stores only the pooled embedding (rollout_eval/extract_features_jpeg.py,
unchanged, run with the so400m ENCODER.json) and the counterpart_ext text embeddings are encoded separately (ext_texts.py,
same counterpart_ext() imported from experiments/spatial/extract_spatial.py).

Head: refit of the selected config on ALL pool rows (`pool & usable`, train/val of non-held-out tasks; held-out tasks 11/85/89
asserted absent), the same recipe as final_m2 `final`'s refit but WITHOUT touching held-out rows (fit_head_gc.py). Sanity:
refit of one LOTO fold must reproduce the stored OOF logits.

Thresholds (two score dirs, both reported):
- `pooled`: the M2 selection's pooled-OOF thresholds (m2_selection.json `thresholds_logit`).
- `v2`: THRESHOLD_RULE_V2.md (rollout_eval/thr_v2.py) applied to this config's LOTO OOF logits in
  spatial_loto/runs/siglip-so400m-p14-384 (non-held-out pool only).

Comparison target: scores/oracle_v2_v3joint_thrv2 (same table, same frames, v3_joint base head, v2 thresholds).
Domain note: training features were extracted from mp4 frames (PyAV decode); rollouts are JPEG frames written by the shadow
logger. verify_parity_so400m.py checks the encoder/preprocessing path against cached so400m training features and reports
the JPEG-q90 cosine on the same frames. All rollout numbers are EXPLORATORY (PROTOCOL_V3).

Files: extract_so400m.sbatch / run_extract_so400m.sh (GPU), ext_texts.py, fit_head_gc.py, gc_head.py (score_rollouts
--head-callable), score_so400m.sbatch (CPU), submit.sh, verify_parity_so400m.py.

## CPU verification (2026-12-01)
- verify_parity_so400m.py (3 toggled_v1 rows): JPEG-path preprocessing + so400m get_image_features vs cached spatial so400m
  embedding: max|diff| 4.7e-05, cos 1.0000; get_image_features == vision pooler_output exactly. Same frame re-saved as JPEG q90:
  cos 0.967-0.979 (domain gap rollouts JPEG vs training mp4; not corrected).
- fit_head_gc.py: fold-70 refit uses the identical 69,338 train / 22,420 pred rows as the stored LOTO fit, epoch-1 loss equal to
  1e-10, logits corr 0.9998 (max |diff| 0.64, mean 0.13): float drift across CPU types over 20 epochs, not a data difference.
  Pool head: 88,631 rows (24,954 pos), d_in 3458; thresholds pooled {inside .689, open -4.950, toggled_on -6.521},
  rule v2 {inside .684, open -3.489, toggled_on -5.113}.
- End-to-end CPU dry run on 24 rollout rows (features/fa0407dc184cf8ff_vis_sub24, dryrun/): extract -> ext_texts (query
  re-encode diff 0) -> score_rollouts (both thresholds) -> report_so400m.py. Numbers in dryrun/ are plumbing only.
