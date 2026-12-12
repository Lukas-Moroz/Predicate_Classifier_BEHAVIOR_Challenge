# OPEN state recognition

[Contact sheet](contact_sheet.png) · [All 24 per-task results](per_task_metrics.csv) · [Example provenance](example_provenance.csv) · [Verification log](verification.log)

## Verified overall results

These are equal-weight means across 24 leave-one-task-out development folds, on 248,011 usable rows (64,836 OPEN) from familiar scenes. The visual model uses simulator-projected crops. For the strict balanced accuracy, the evaluation chooses each fold's threshold from the other folds' saved scores and labels. AUROC is threshold-free.

| Method | Strict balanced accuracy | Mean AUROC |
|---|---:|---:|
| Frozen SigLIP base | 0.879327359308177 | 0.9388521551428745 |
| Normalized elapsed time | 0.5665634632289535 | 0.562479145957769 |
| Frozen SigLIP SO400M, encoder-size ablation | 0.8828679303049828 | 0.9440437193794459 |

The base model leads the elapsed baseline in 23 of 24 folds. Task 8 is the exception (0.502793 vs 0.662196 balanced accuracy, 0.518029 vs 0.735642 AUROC). SO400M also leads in 23 of 24 folds.

- Base and elapsed-time strict balanced accuracies and the base AUROC are stored in [results_open_v2.json](../../verifier_v2/model/experiments/strict_threshold/open_v2/results_open_v2.json). The elapsed-time AUROC and both methods' per-task AUROCs are in [selection.json](../../verifier_v2/model/experiments/open_v2_loto/selection.json). The comparison figure displays the base AUROC.
- SO400M results are stored in [report.json](../../verifier_v2/model/experiments/open_v2_so400m/report.json). The two recommended figures depict the base model.
- The separate OPEN v2 evaluation for task 11 and new-scene tasks 82, 83 and 86 has a [protocol](../../verifier_v2/model/experiments/open_v2_heldout/PROTOCOL.md) and an [in-sample verification file](../../verifier_v2/model/experiments/open_v2_heldout/verify/verify_pool.json). Its final metrics and prediction files were absent from the inspected workspace.

## Figures for the slides

- **Slide 12** — Use [open-v2-headline.png](../../verifier_v2/report/talk_media_dec03/open-v2-headline.png). If you include both AUROCs in the slide text, use 0.939 for SigLIP and 0.562 for elapsed time.
- **Slide 13** — Use [a_open_v2_per_task_v2.png](../../verifier_v2/report/figs/a_open_v2_per_task_v2.png). Caption it “Leave-one-task-out generalization in familiar scenes.” The per-task CSV contains row counts, both metrics and both thresholds for every fold.
- **Slide 13 examples** — Use the same-microwave sequence from task 40, episode 8000. [Frame 974](correct_closed_t40_e8000_f0974.png) is correctly CLOSED, [frame 978](false_negative_t40_e8000_f0978.png) is a slightly open false negative, and [frame 1260](correct_open_t40_e8000_f1260.png) is correctly OPEN. The existing [microwave-open-labels.png](../../verifier_v2/report/talk_media_dec03/microwave-open-labels.png) contains all three crops with simulator labels. Add the model predictions from the CSV when using that figure. For an example from the weakest fold, the sheet includes the task 8 cabinet false negative.

## Example sources

The [prediction index](../../verifier_v2/model/experiments/open_v2_loto/pred_index.parquet) joins the model's saved per-fold logits to [samples.parquet](../../verifier_v2/train_sets/open_v2/samples.parquet) and [samples_extra.parquet](../../verifier_v2/train_sets/open_v2/samples_extra.parquet) by sample ID. The example CSV names the precise prediction array, frame, video, crop, simulator label, model decision and fold threshold for each image. The closed and near-threshold microwave crops reuse two existing full-frame PNGs and match the recorded video crops pixel for pixel. The other four crops were extracted from existing frames using the stored crop coordinates. The first three appear in the existing microwave label figure.

## Included presentation figures

- Slide 12 · [OPEN headline](open-v2-headline.png)
- Slide 13 · [Leave-one-task-out comparison](a_open_v2_per_task_v2.png)
- Slide 13 · [Microwave simulator labels](microwave-open-labels.png)
- Start with the [contact sheet](contact_sheet.png) or show the scored microwave crops in order: [974, correctly CLOSED](correct_closed_t40_e8000_f0974.png), [978, false negative](false_negative_t40_e8000_f0978.png), [1260, correctly OPEN](correct_open_t40_e8000_f1260.png).
- [Per-task metrics](per_task_metrics.csv) · [Example provenance](example_provenance.csv)
