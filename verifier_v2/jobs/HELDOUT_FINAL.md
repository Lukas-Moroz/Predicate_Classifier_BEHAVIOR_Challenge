# Owner-run one-time held-out evaluations

Run only after the model selection and threshold choices are frozen and the owner decides to open the corresponding reserve. Commands are independent. The exact held-out results remain unopened by this workstream.

## Frozen OPEN v2

This is the pre-registered new-scene test on 82, 83, and 86, with task 11 reported separately. Run in a suitable KOA CPU allocation. [Protocol](../model/experiments/open_v2_heldout/PROTOCOL.md)

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_heldout &&
bash run.sh final --i-confirm-heldout --threads 3
```

## Fine-tuned OPEN v2

This tests the frozen last-four-layer refit on the OPEN v2 reserve. Use the owner-confirmed Slurm submission from the KOA login shell. [Recipe and protocol](../model/experiments/finetune_v2/DESIGN.md)

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2 &&
sbatch --partition=gpu,kill-shared --export=ALL,HELDOUT_CONFIRM=yes heldout_gpu.sbatch
```

## Spatial M2

This tests the pinned so400m GC configuration on the legacy reserve, including INSIDE 85 and TOGGLED_ON 89. Treat previously evaluated OPEN task 11 separately. Run in a suitable KOA CPU allocation. [Frozen selection](../model/experiments/spatial_loto/final_m2/m2_selection.json)

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial_loto &&
bash final_m2.sh final --i-confirm-m2 --threads 3
```

The joint model reserve requires completed development selection and a pinned checkpoint before its exact invocation can be specified. Its task reservation is already recorded. [Joint design](DESIGN.md) · [Reservation](../overnight/HELDOUT_V3.md)
