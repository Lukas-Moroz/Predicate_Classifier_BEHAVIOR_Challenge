"""Train a two-output RGB classifier on disjoint pilot episodes."""

import argparse
import json
import os
from pathlib import Path
import platform
import random

import matplotlib
import numpy as np
import pandas as pd
import pyarrow
import torch
from torch import nn
from torch.utils.data import DataLoader

from data import DOORS, TARGET_COLUMNS, TARGETS, PilotImages, load_pilot, sha256, split_episodes
from report import (
    PHASE_BINS, binary_metrics, comparison_scores, fit_baselines, plot_confusion, plot_history,
    prediction_report, score_predictions, write_json,
)

HERE = Path(__file__).resolve().parent


class DoorCNN(nn.Sequential):
    def __init__(self):
        layers = []
        channels = 3
        for width in (16, 32, 48, 64):
            layers.extend((nn.Conv2d(channels, width, 3, stride=2, padding=1, bias=False),
                           nn.BatchNorm2d(width), nn.ReLU(inplace=True)))
            channels = width
        # Fixed 128×128 inputs yield 8×8 here. Non-overlapping 2×2 means keep the original 4×4 features.
        super().__init__(*layers, nn.AvgPool2d(2, stride=2), nn.Flatten(), nn.Linear(64 * 4 * 4, len(DOORS)))


def initialize(seed, threads, device):
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but PyTorch cannot access a GPU")


def loader(dataset, config, shuffle, device):
    return DataLoader(dataset, batch_size=config["batch_size"], shuffle=shuffle, num_workers=config["workers"],
                      pin_memory=device.type == "cuda", persistent_workers=config["workers"] > 0,
                      generator=torch.Generator().manual_seed(config["seed"]))


def run_epoch(model, batches, objective, device, optimizer=None, max_batches=None, verify_update=False):
    training = optimizer is not None
    model.train(training)
    losses = []
    sizes = []
    scores = []
    with torch.set_grad_enabled(training):
        for step, (images, labels) in enumerate(batches, start=1):
            images = images.to(device=device, dtype=torch.float32, non_blocking=True).div_(255)
            labels = labels.to(device=device, non_blocking=True)
            if training:
                optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            loss = objective(logits, labels)
            if training:
                if verify_update:
                    parameter = model[-1].weight
                    before = parameter.detach().clone()
                    if not torch.isfinite(loss).item():
                        raise RuntimeError("Nonfinite smoke-test loss")
                loss.backward()
                optimizer.step()
                if verify_update:
                    if device.type == "cuda":
                        torch.cuda.synchronize(device)
                    if (not torch.isfinite(parameter).all().item() or torch.equal(before, parameter)
                            or optimizer.state[parameter]["step"].item() != 1):
                        raise RuntimeError("Smoke test did not complete a finite parameter update")
            else:
                scores.append(logits.sigmoid().cpu().numpy())
            losses.append(loss.detach())
            sizes.append(len(labels))
            if step == max_batches:
                break
    loss_values = torch.stack(losses).cpu().numpy()
    return float(np.average(loss_values, weights=sizes)), np.concatenate(scores) if scores else None


def save_checkpoint(output, name, state):
    pending = output / f".{name}.tmp"
    torch.save(state, pending)
    pending.replace(output / name)


def train(args, settings, rows, image_paths, events, splits):
    initialize(settings["seed"], args.threads, args.device)
    device = torch.device(args.device)
    data = {}
    for split, manifest in splits.items():
        ids = [episode["episode_index"] for episode in manifest["episodes"]]
        data[split] = rows[rows.episode_index.isin(ids)].reset_index(drop=True)
    train_rows = data["train"].loc[lambda frame: frame.primary & frame.visible]
    validation_rows = data["validation"]
    validation_rows = validation_rows.loc[
        validation_rows.primary & validation_rows.visible & validation_rows.door_skill
    ]
    baselines = fit_baselines(train_rows)
    priors, phase_rates = baselines
    door_priors = priors[:len(DOORS)]
    if not np.all((door_priors > 0) & (door_priors < 1)):
        raise ValueError("Each training door needs visible, unflagged examples of both classes")
    train_batches = loader(PilotImages(train_rows, image_paths), settings, True, device)
    # Per-door inverse-frequency weights, normalized to unit mean on the training labels.
    weights = torch.as_tensor(np.stack([0.5 / (1 - door_priors), 0.5 / door_priors]), dtype=torch.float32, device=device)
    bce = nn.BCEWithLogitsLoss(reduction="none")

    def objective(logits, labels):
        return (bce(logits, labels) * torch.where(labels.bool(), weights[1], weights[0])).mean()

    model = DoorCNN().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=settings["learning_rate"],
                                  weight_decay=settings["weight_decay"])
    settings["train_open_priors"] = dict(zip(TARGETS, priors.tolist()))
    settings["phase_bin_open_rates"] = phase_rates.tolist()
    settings["loss_weights_closed_open"] = weights.cpu().tolist()
    settings["deterministic_algorithms"] = torch.are_deterministic_algorithms_enabled()
    if device.type == "cuda":
        gpu = torch.cuda.get_device_properties(device)
        settings["gpu"] = {"name": gpu.name, "memory_bytes": gpu.total_memory,
                           "compute_capability": [gpu.major, gpu.minor], "cudnn": torch.backends.cudnn.version()}
        print(f"CUDA device: {settings['gpu']} | PyTorch {torch.__version__} | CUDA {torch.version.cuda}", flush=True)
    write_json(args.output / "training_config.json", settings)

    if args.smoke:
        loss, _ = run_epoch(model, train_batches, objective, device, optimizer, max_batches=1, verify_update=True)
        checkpoint = {"model": model.state_dict(), "optimizer": optimizer.state_dict(), "optimizer_updates": 1}
        save_checkpoint(args.output, "smoke.pt", checkpoint)
        write_json(args.output / "optimizer_update.json", {
            "device": args.device, "deterministic_algorithms": settings["deterministic_algorithms"],
            "optimizer_updates": 1, "parameter_changed": True, "loss": loss,
        })
        print(f"{args.device} smoke passed one optimizer update, loss {loss:.4f}", flush=True)
        return

    validation_batches = loader(PilotImages(validation_rows, image_paths), settings, False, device)
    truth = validation_rows[TARGET_COLUMNS[-1]].to_numpy()
    if np.unique(truth).size != 2:
        raise ValueError("Validation door-skill slice must contain open and closed cabinet examples")

    history = []
    best_score = -float("inf")
    for epoch in range(1, settings["epochs"] + 1):
        train_loss, _ = run_epoch(model, train_batches, objective, device, optimizer, args.max_train_batches)
        validation_loss, scores = run_epoch(model, validation_batches, objective, device)
        validation_scores = comparison_scores(validation_rows, scores, baselines)
        balanced = {}
        for method, values in validation_scores.items():
            cabinet_scores = values[:, -1]
            balanced[method] = binary_metrics(
                truth, score_predictions(cabinet_scores, method), cabinet_scores,
            )["balanced_accuracy"]
        current = balanced["rgb"]
        history.append({
            "epoch": epoch, "train_loss": train_loss, "validation_loss": validation_loss,
            "validation_balanced_accuracy": current, "majority_balanced_accuracy": balanced["majority"],
            "phase_balanced_accuracy": balanced["phase"],
        })
        state = {"epoch": epoch, "model": model.state_dict(), "optimizer": optimizer.state_dict(),
                 "validation_balanced_accuracy": current, "doors": DOORS, "architecture": "DoorCNN"}
        save_checkpoint(args.output, "last.pt", state)
        if current > best_score:
            best_score = current
            save_checkpoint(args.output, "best.pt", state)
        pd.DataFrame(history).to_csv(args.output / "training_curves.csv", index=False)
        plot_history(history, args.output / "training_curves.png")
        print(f"Epoch {epoch:02d} train loss {train_loss:.4f} validation balanced accuracy {current:.4f}", flush=True)

    best = torch.load(args.output / "best.pt", map_location=device, weights_only=True)
    model.load_state_dict(best["model"])
    print(f"Evaluating checkpoint from epoch {best['epoch']}", flush=True)
    for split in ("validation", "test"):
        eval_batches = loader(PilotImages(data[split], image_paths), settings, False, device)
        _, scores = run_epoch(model, eval_batches, objective, device)
        result = prediction_report(data[split], scores, baselines, events, settings["transition_window_seconds"],
                                   args.output, split)
        plot_confusion(result, args.output / f"{split}_confusion_matrix.png")
        for method, metrics in result["primary_visible_door_skill"].items():
            print(f"{split} visible door skills {method}: {metrics['cabinet']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=HERE.parent / "data" / "dataset")
    parser.add_argument("--limits", type=Path, default=HERE.parent / "evidence" / "joint_limits.json")
    parser.add_argument("--splits", type=Path, default=HERE.parent / "data" / "splits.json")
    parser.add_argument("--config", type=Path, default=HERE / "config.json")
    parser.add_argument("--output", type=Path, required=True, help="New directory for this run")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--threads", type=int, default=4)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inspect", action="store_true", help="Validate data and write the split manifest only")
    mode.add_argument("--smoke", action="store_true", help="Verify one optimizer update on a real training batch")
    parser.add_argument("--epochs", type=int, help="Override the configured epoch count")
    parser.add_argument("--workers", type=int, help="Override the configured DataLoader worker count")
    parser.add_argument("--max-train-batches", type=int, help="Limit training batches per epoch for smoke tests")
    args = parser.parse_args()
    settings = json.loads(args.config.read_text())
    for key in ("epochs", "workers"):
        if getattr(args, key) is not None:
            settings[key] = getattr(args, key)
    if (settings["epochs"] < 1 or settings["batch_size"] < 1 or settings["workers"] < 0 or args.threads < 1
            or settings["transition_window_seconds"] <= 0
            or (args.max_train_batches is not None and args.max_train_batches < 1)):
        parser.error("Invalid epoch, batch, worker, thread, or window setting")
    settings.update({
        "device": args.device, "threads": args.threads, "max_train_batches": args.max_train_batches,
        "dataset": str(args.dataset.resolve()), "joint_limits": str(args.limits.resolve()),
        "architecture": "DoorCNN", "input": "uint8 RGB divided by 255", "model_probability_threshold": 0.5,
        "checkpoint_selection": "highest cabinet balanced accuracy on validation visible unflagged door skills; "
                                "earliest epoch on ties",
        "train_selection": "exclude flag_any and flag_not_in_view",
        "primary_evaluation": "exclude flag_any; report visible and visible door-skill slices",
        "visibility": "not flag_not_in_view (projected center or at least 25% projected box, no occlusion check)",
        "cabinet_score": "max of door scores; threshold implements left OR right",
        "baseline_training_selection": "same visible unflagged training rows as RGB",
        "phase_baseline": f"train-only open rate in {PHASE_BINS} bins of normalized episode progress; "
                          "offline baseline uses episode length",
        "smoke": args.smoke,
        "versions": {"python": platform.python_version(), "torch": str(torch.__version__),
                     "torch_cuda_build": torch.version.cuda, "numpy": np.__version__, "pandas": pd.__version__,
                     "pyarrow": pyarrow.__version__, "matplotlib": matplotlib.__version__},
    })
    rows, episodes, image_paths, events, source = load_pilot(args.dataset, args.limits)
    splits = split_episodes(rows, episodes, args.splits)
    source["split_file_sha256"] = sha256(args.splits)
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "split_manifest.json", {"source": source, "splits": splits})
    for split, manifest in splits.items():
        ids = [ep["episode_index"] for ep in manifest["episodes"]]
        print(f"{split}: {manifest['n_episodes']} episodes {ids}, {manifest['n_frames']} frames, "
              f"{manifest['class_counts']}", flush=True)
    if not args.inspect:
        train(args, settings, rows, image_paths, events, splits)


if __name__ == "__main__":
    main()
