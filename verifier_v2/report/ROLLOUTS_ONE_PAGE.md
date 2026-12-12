# Rollout verification · EXPLORATORY

The frozen v3_joint head scored 85 test-only π0.5 shadow-mode episodes. The robot policy ran independently. Both crop sources were scored on the same 159,640 geometrically visible frames, using the same model and rule-v2 thresholds. Episode counts include episodes with zero visible scored frames. [Paired v3 report](../rollout_eval/SCORES_V3_oracle_v3_detector_v3.md) · [Threshold rule](../rollout_eval/THRESHOLD_RULE_V2.md)

| Task and predicate | Episodes | Positive frames | AUROC, simulator → detector | FPR, simulator → detector | TPR, simulator → detector |
|---|---:|---:|---|---|---|
| Picking up trash · inside | 39 | 11,313 | .706 → .662 | 2.3% → 2.7% | 11.3% → 7.8% |
| Turning on radio · toggled_on | 45 | 15 | .566 → .630 | 69.6% → 32.1% | 73.3% → 46.7% |
| Clearing food into fridge · inside | 1 | 0 | — | 0.0% → 0.3% | — |
| Clearing food into fridge · open | 1 | 0 | — | 15.9% → 17.9% | — |

- **Trash.** Detector crops reduced ranking performance and recall. The detector found fewer than one in twelve visible positive frames at the tested operating point.
- **Radio.** Detector crops reduced false alarms and recall. The 15 positive frames each occurred at the end of a successful rollout, which limits interpretation of ranking and recall.
- **Fridge.** Both rows come from the same episode. It provides a false-positive check only.

[Oracle frame metrics](../rollout_eval/scores/oracle_v3_v3joint_thrv2/aggregate.json) · [Detector frame metrics](../rollout_eval/scores/detector_v3_v3joint_thrv2/aggregate.json)

[Six-second simulator clip](talk_media_dec03/trash-placement-6s.mp4) · [Three-frame slide](talk_media_dec03/trash-placement-stills.png)
