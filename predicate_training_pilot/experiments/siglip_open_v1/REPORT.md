# Cabinet OPEN pilot with frozen SigLIP

The native-RGB crop dataset and matched held-out baseline evaluation are complete. Frozen-SigLIP training is blocked on an accessible standalone SigLIP checkpoint and an authenticated KOA Slurm session. This experiment has no SigLIP checkpoint, embeddings, predictions, or Slurm job IDs.

## Dataset and labels

The pilot uses task 0008, `rearranging_kitchen_furniture`, in one scene. The ten episodes come from `behavior-1k/2026-challenge-demos@4f50b44796641a4d526a19d9aeadc8aa51e2f2c2` and `behavior-1k/2026-challenge-rawdata@f9d2901112993d75684223820eec70722806c2c4`. The experiment hashes the source video, state and label files, camera tables, annotation files, QC index, split, and asset geometry in the [dataset manifest](dataset/manifest.json). The native head-camera stream is 720 × 720 HEVC at 30 Hz. Taking every third published frame preserves the existing 10 Hz QC samples.

BDDL's unary `open` maps through OmniGibson's BDDL backend to the `Open` object state. For this one-sided asset, `top_cabinet_tynnnw_1` is OPEN if either recorded hinge angle is **strictly greater** than its lower limit plus 5% of its joint range. Both limits are approximately 0–110°, so the cutoff is about 5.5° per door. The crop builder independently reapplied this rule to the serialized joints and checked both angle fractions and cabinet labels against the existing QC artifacts. The offline reconstruction uses the audited OmniGibson 3.9.2 semantics and version-checked cabinet limits. [BDDL predicate](../../../../bddl3/bddl/predicates.py) · [Backend mapping](../../../../OmniGibson/omnigibson/utils/bddl_utils.py) · [Open state](../../../../OmniGibson/omnigibson/object_states/open_state.py) · [Limits](../../evidence/joint_limits.json)

The published RGB frame `f` uses simulator row `max(f − 2, 0)`. RGB base-motion and door-motion audits both favored −2 in 10/10 episodes. The separate proprioception audit favored −1, and the depth consistency audit found mixed best offsets across episodes. This pilot uses RGB and retains the existing QC flag on frame-offset disagreements and other uncertain samples. All 146 flagged samples are excluded from model fitting and primary metrics. Transition and near-threshold diagnostics retain flagged samples explicitly. The decoder checks each source PTS against the exact expected 30 Hz frame ID before joining a crop. [Base-motion audit](../../evidence/alignment_visual_base.jsonl) · [Door-motion audit](../../evidence/alignment_visual_cabinet.jsonl) · [Depth audit](../../evidence/validation_v2/depth_geometry_summary.json) · [QC summary](../../evidence/label_qc_summary.json)

| Split | Whole episodes | All OPEN / closed | Visible unflagged OPEN / closed | Door skills OPEN / closed |
|---|---|---:|---:|---:|
| Train | 1600, 1601, 1603, 1605, 1606, 1609 | 18,488 / 2,426 | 11,979 / 1,772 | 5,998 / 1,189 |
| Validation | 1604 | 2,918 / 552 | 1,873 / 350 | 792 / 156 |
| Test | 1602, 1607, 1608 | 8,415 / 1,317 | 5,207 / 1,133 | 2,611 / 577 |

## Crop validation

The crop uses simulator-provided localization. The builder projects a fixed cabinet-local box formed by the USD visual link boxes for the body and both closed doors, with 2 cm local padding. It applies the object's scene scale and pose, the simulator robot base pose at row `f − 2`, and the published `observation.robot2cam_pose.zed_link_camera_0` extrinsic at `f`. The projection applies the camera's OpenGL-to-optical axis conversion and the repository's 720 × 720 calibration (`fx = fy = 306`, `cx = cy = 360` pixels). It clips the box at depth 5 cm, projects its corners and clipped edges, pads the native rectangle by 25% of its longest projected side with an 8 px minimum, and clips to the original image. Crops are decoded on demand at native resolution before encoder preprocessing.

Review of 40 open/closed door-skill samples from all ten episodes showed that the projected cabinet, door edges, and visible cavity correspond to the RGB evidence. Green marks the body, cyan and magenta the articulated doors, and yellow the actual crop. Articulated door outlines are used only in previews. Using a fixed box prevents the crop coordinates from directly encoding the joint angles. Wide-open door tips can extend beyond the crop or camera image, and the crop can include adjacent cabinetry, manipulators, and other scene context. Frustum eligibility follows the original QC visibility heuristic, which cannot establish occlusion or visibility of both doors. An initial full-door-sweep crop covered the entire frame on 4,825 of 6,340 clean visible test samples. The fixed closed-door projection reduced that count to 1,087 and retained a median 67% of the original image area. This is an **oracle-grounding upper-bound** experiment. The model receives only the RGB crop. [Projection code](dataset.py) · [Overlay sheet 1](dataset/contact-1.jpg) · [Overlay sheet 2](dataset/contact-2.jpg) · [Overlay sheet 3](dataset/contact-3.jpg) · [Overlay sheet 4](dataset/contact-4.jpg)

## Model and KOA status

The implementation uses the frozen SigLIP vision encoder's native attention-pooled global embedding. The linear probe is a single affine logit. The MLP adds one 128-unit ReLU layer before the logit. Both use the same features and training examples, class-weighted binary cross entropy, AdamW with learning rate 0.001 and weight decay 0.0001, head batch 128, seed 42, and at most 30 epochs. Checkpoint selection uses balanced accuracy at a 0.5 cutoff on visible, unflagged validation door skills. The first best epoch wins, and training stops after five non-improving epochs. The offline loader requires a complete pinned native SigLIP snapshot with safetensors and its original processor configuration, rejects incompatible model types, checks for missing vision weights, and records the model ID, revision, hashes, preprocessing settings, and runtime versions. The exact encoder weights and preprocessing are pending checkpoint selection. [Training code](train.py) · [Configuration](config.json)

No compatible standalone checkpoint was found in the inspected Hugging Face, Torch, or project caches. The shared OpenPI checkpoint is an integrated JAX policy whose SigLIP So400m/14 tower emits patch tokens with `pool_type="none"`. It cannot supply the pretrained native pooled embedding required by this experiment. No download or installation was attempted. The isolated Apptainer image contains PyTorch 2.7.0+cu128. It lacks Transformers and ships a Hugging Face Hub version incompatible with the shared OpenPI Transformers package when appended as a whole site-packages directory. An isolated CPU import check loaded `SiglipVisionModel` and `AutoImageProcessor` using only the shared installation's Transformers 4.53.2, Hugging Face Hub 0.34.4, and Tokenizers 0.21.1 overlaid read-only, while preserving the image's native PyTorch 2.7.0+cu128. The Slurm launcher uses the same selective overlay. [Local cache and scheduler checks](preflight.log) · [Dependency checks](environment-check.log) · [Selective overlay check](selective-dependency-check.log)

The live desktop exposes no NVIDIA devices and no `squeue`, `sacct`, or `sbatch`. Noninteractive SSH to `koa.its.hawaii.edu` returned `Permission denied (keyboard-interactive)`. Live status and duplicate-job checks could therefore not be completed. Existing logs confirm preflight **15668772** ran a CUDA tensor operation on a Quadro RTX 5000 and CNN job **15668818** failed during `adaptive_avg_pool2d_backward_cuda` under strict determinism. The subsequent fixed-pooling smoke completed one CPU optimizer update. In the SigLIP path, the encoder runs under no-grad, and backward runs only through affine layers and ReLU. The batch scripts keep strict determinism with `CUBLAS_WORKSPACE_CONFIG=:4096:8`, eager vision attention, and non-fused, non-foreach AdamW. The CUDA smoke requires both heads to receive finite gradients, update parameters, and reload identical predictions from checkpoints before the full training path accepts the run. The CUDA path remains unverified. [Historical GPU preflight](../../../gpu_preflight/predicate-preflight-15668772.log) · [CNN failure](../../training/cabinet-door-pilot-15668818.log) · [Fixed-pooling CPU smoke](../../training/runs/qc-cpu-verification.FNN4wQ/smoke/optimizer_update.json) · [Slurm script](train.sbatch)

## Held-out evaluation

Scores below use the same 3,188 visible and unflagged test door-skill frames. The elapsed-time interval and task-phase state machine use parameters previously fit on the same six train episodes. Task phase has oracle annotation spans and within-skill progress. The CNN scores come from the existing QC CPU checkpoint evaluation and were joined by episode and frame with label, alignment, and flag checks. The primary held-out CNN comparison does not retrain the checkpoint.

| Method | Balanced accuracy | AUROC | OPEN precision | OPEN recall | OPEN F1 | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|
| Majority | .500 | .500 | .819 | 1.000 | .901 | 0 / 577 / 0 / 2611 |
| Elapsed time | .816 | .816 | .929 | .962 | .946 | 386 / 191 / 98 / 2513 |
| Task phase | .943 | .943 | 1.000 | .886 | .940 | 577 / 0 / 297 / 2314 |
| Existing CNN | .500 | .533 | .819 | 1.000 | .901 | 0 / 577 / 0 / 2611 |
| Frozen SigLIP linear | Pending | | | | | |
| Frozen SigLIP MLP | Pending | | | | | |

Task phase earned balanced accuracy of .933, .941, and .955 on episodes 1602, 1607, and 1608. The corresponding elapsed-time scores were .877, .782, and .782. The 95% percentile intervals from enumerating the 27 ordered episode bootstrap resamples were [.935, .952] for phase and [.782, .857] for elapsed time. These are descriptive pilot intervals based on three episodes.

No evaluated baseline matched any of the three visible openings or three visible closings within ±0.5 s. Matching is one-to-one and requires adjacent visible predictions and a visible bracket around each raw event. The ±2 percentage point band around the 5% threshold contained 27 visible test frames, 13 open and 14 closed, all QC-flagged. In this diagnostic slice, balanced accuracy was .500 for majority, phase, and CNN, and .341 for elapsed time. The slice is useful for inspecting failure modes and has no clean threshold samples. [Evaluation code](evaluate.py) · [Test metrics](baselines/test_metrics.json) · [Validation metrics](baselines/val_metrics.json) · [Confusion matrices](baselines/test_door_skill_confusion.png) · [Example timeline](baselines/test_episode_1607.png) · [Event matches](baselines/test_events.csv)

## Next experiment

From an authenticated KOA session, check `squeue` and `sacct` for existing jobs. Use a complete local cache snapshot for the team's native SigLIP encoder, if available. The batch launcher expects a path ending in `models--ORG--MODEL/snapshots/REVISION`. Export `PILOT_TRANSFORMERS_SITE` with the compatible shared site's path and run the following from this experiment directory. Verify the smoke job reached `COMPLETED` and produced its success record before submitting full training.

```bash
export PILOT_TRANSFORMERS_SITE=/mnt/lustre/koa/scratch/lmoroz/og/pi05/openpi-comet-b1k/.venv/lib/python3.11/site-packages
squeue -u "$USER" -n siglip-open-v1
sacct -j 15668772,15668818 -o JobID,JobName,State,ExitCode
# Set snapshot to the absolute path of the verified local cache revision.
smoke_job=$(sbatch --parsable --time=00:15:00 train.sbatch smoke "$snapshot")
smoke_job=${smoke_job%%;*}
sacct -X -j "$smoke_job" -o JobID,State,ExitCode,Elapsed,NodeList
# After checking sacct and runs/smoke-<job-id>/results/cuda-smoke-passed.json
sbatch train.sbatch full "$snapshot" "$smoke_job"
```

The full job writes embeddings at `runs/full-<job-id>/results/features.pt`, selected head checkpoints at `runs/full-<job-id>/results/{linear,mlp}.pt`, validation curves, predictions, plots, data and encoder fingerprints, and GPU logs under this experiment. One validation episode and three test episodes from a single task and scene are insufficient for strong generalization claims. After completing the probe, the next perception experiment should test matched viewpoints with the cabinet on opposite sides of the opening threshold, including failed or incomplete interactions, to distinguish recognition of door state from elapsed time, arm pose, and phase cues.

[Dataset and evaluation log](dataset-and-baselines.log) · [Source and artifact verification](final-verification.log)
