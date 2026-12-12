# Grounding (PROTOCOL_V3 exp. 3): can an open-vocabulary detector replace simulator boxes? — dev-sample results

**Data.** 300 frames / 558 rows from the LOTO selection pool only (train+val, label ≠ −1; `make_dev_sample.py`, seed 0):
open_hard 120 frames / 246 rows, inside_v2 100 / 232, toggled_v1 80 / 80 (the fax task is held out, so there are no fax rows).
No test_episode or test_heldout_task row was used. The selection rule (`SELECTION_RULE.md`) was written before any result.

**Choice (verified, frozen rule).** OWLv2 base-patch16-ensemble @`cfd3195`, τ = 0.01 (always take the best box), pair rule
`top1`. It scores a macro IoU of **0.528** between the detector crop and the oracle crop, against 0.510 for Grounding DINO tiny @`a2bb814`. Higher τ made
things worse, because it adds full-frame fallbacks. Full grid: `dev_sample/eval/selection.csv`. Both checkpoints are pinned and match the upstream
LFS sha256, and both load offline (`logs/LOAD_CHECK.json`, `DETECTOR.json`).

## Verified numbers (OWLv2, selected config; `dev_sample/eval/tables.md`)
| dataset | rows | top-1 IoU≥0.5 | IoU≥0.3 | right box anywhere in top-10 | crop IoU vs oracle crop | full-frame IoU vs oracle crop |
|---|---|---|---|---|---|---|
| open_hard (exact raw boxes) | 246 | **0.38** | 0.52 | 0.82 | 0.42 | 0.41 |
| · cabinet / fridge / microwave | 105/84/57 | 0.19 / 0.44 / 0.63 | 0.33/0.58/0.77 | 0.77/0.93/0.75 | 0.25/0.52/0.57 | |
| · target / distractor | 124/122 | 0.48 / 0.27 | | 0.90/0.75 | 0.53/0.30 | |
| toggled_v1 (approx. ref) | 80 | 0.23 | 0.66 | 0.33 | 0.42 | 0.14 |
| · microwave / modem / radio | 27/27/26 | 0.67 / 0.00 / 0.00 | 0.70/0.33/0.96 | | 0.56/0.28/0.42 | |
| inside_v2 (union of both detections vs union ref) | 232 | 0.53 | 0.82 | – | 0.75 | 0.81 |

- **Instance disambiguation (open_hard, 68 rows in frames with ≥2 listed cabinets):** the top box is the queried instance
  in **25 %** of these rows and another listed cabinet in 37 %. The query ("the cabinet is open") does not say which cabinet, so
  every cabinet row in a frame gets the same crop. Grounding DINO: 13 % / 19 %.
- **Relational (inside):** the item's centre lies inside the oracle union box in 92 % of rows, and both nouns always return a box (τ = 0.01).
  Per-object oracle boxes are **not stored** for inside_v2, so per-object IoU cannot be measured. The container box covers only part of the union
  box (mean IoU 0.37).
- **Bootstrap 95 % CI over frames** (open_hard top-1 IoU≥0.5 and crop IoU): `dev_sample/eval/summary.json`.
- **Checks:** the padding inversion used as the inside/toggled reference matches the real raw boxes with IoU 0.98 (min 0.95) when the crop does not
  touch the image border, but only 0.65 when it does. CPU-verify detections (job code path) are bit-identical to the dev caches on all 35 shared
  frames. Every row is kept: no-detection rows get the full frame plus a `no_detection*` flag (exercised at τ = 0.1).

## Interpretation (not verified beyond the above)
1. **Detection is mostly fine; choosing the instance is the bottleneck.** For open_hard, the right box is among the top 10 in 82 % of rows but ranked first in
   only 38 %. Cabinets are the worst case (many look-alike instances, and only some are listed). Distractor rows suffer most, because their object is usually not the
   most salient instance of its category.
2. **Small objects: the oracle reference is loose, not the detector wrong.** Radio and modem detections lie inside the reference box (100 % / 85 % of
   centres) but cover about 30–40 % of its area. The reference is a padded closed-state AABB, so IoU≥0.5 understates localisation. In the contact sheet,
   some oracle boxes point at objects hidden behind a fridge door, because projection ignores occlusion, so low IoU there is not a detector failure.
3. For open_hard and inside, the detector crop is no closer to the oracle crop than the full frame (inside oracle crops cover about 80 % of the frame). The
   expected cost of non-privileged grounding is therefore concentrated in cabinet and distractor rows. Whether it hurts the verifier is the actual exp-3 quantity
   (ΔLOTO balanced accuracy). That has not been measured yet: it needs the GPU job (`SUBMIT.md`), then feature extraction and LOTO in the model pipeline.

Caveat: the dev sample is small (13–27 rows per category in toggled/inside). Treat per-category numbers as ±0.1–0.2.
