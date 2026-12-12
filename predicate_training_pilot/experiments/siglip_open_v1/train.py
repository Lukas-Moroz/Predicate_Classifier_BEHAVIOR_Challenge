"""Offline SigLIP encoder, CUDA smoke test, and controlled linear/MLP training."""
import argparse
import importlib.metadata
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.nn import functional as F

from dataset import PILOT, ROOT, VIDEO, decode, read, sha
from evaluate import evaluate, write_json


def encoder_from(snapshot):
    import transformers
    from transformers import AutoImageProcessor, SiglipVisionModel

    cache_name = snapshot.parent.parent.name
    if snapshot.parent.name != "snapshots" or not cache_name.startswith("models--"):
        raise ValueError("Provide a pinned Hugging Face cache path ending in models--ORG--MODEL/snapshots/REVISION.")
    config = read(snapshot / "config.json")
    if config.get("model_type") not in {"siglip", "siglip_vision_model"}:
        raise ValueError("The pooled-embedding pipeline requires a native SigLIP snapshot.")
    files = sorted(snapshot.glob("model*.safetensors"))
    if not files or not (snapshot / "preprocessor_config.json").is_file():
        raise FileNotFoundError("Supply a complete local SigLIP safetensors snapshot with preprocessing config.")
    processor = AutoImageProcessor.from_pretrained(snapshot, local_files_only=True, use_fast=False)
    model, info = SiglipVisionModel.from_pretrained(
        snapshot, local_files_only=True, use_safetensors=True, attn_implementation="eager",
        output_loading_info=True,
    )
    for key in ("missing_keys", "mismatched_keys", "error_msgs"):
        if info.get(key):
            raise ValueError(f"Vision encoder load issue {key}: {info[key]}")
    weight_index = snapshot / "model.safetensors.index.json"
    if weight_index.exists():
        files.append(weight_index)
    provenance = {
        "snapshot": str(snapshot),
        "model_identifier": cache_name.removeprefix("models--").replace("--", "/"),
        "revision": snapshot.name,
        "sha256": {f.name: sha(f) for f in [snapshot / "config.json", snapshot / "preprocessor_config.json", *files]},
        "preprocessor": processor.to_dict(), "pooling": "native SigLIP attention pooler", "precision": "float32",
        "attention": "eager", "transformers": importlib.metadata.version("transformers"),
        "transformers_origin": str(transformers.__file__),
        "torch": str(torch.__version__), "cuda_build": torch.version.cuda, "gpu": torch.cuda.get_device_name(),
        "package_versions": {name: importlib.metadata.version(name)
                             for name in ("huggingface_hub", "tokenizers", "safetensors", "Pillow", "av")},
    }
    return model.requires_grad_(False).eval().cuda(), processor, provenance


def encode(rows, model, processor, batch_size):
    positions, crops, tensors = [], [], []

    @torch.no_grad()
    def forward(images):
        inputs = processor(images=images, return_tensors="pt")
        output = model(pixel_values=inputs["pixel_values"].cuda()).pooler_output
        if output is None or not torch.isfinite(output).all():
            raise RuntimeError("SigLIP did not yield finite pooled outputs")
        return output.cpu()

    for row, rgb in decode(rows):
        positions.append(row.Index)
        crops.append(rgb.crop((row.x0, row.y0, row.x1, row.y1)))
        if len(crops) == batch_size:
            tensors.append(forward(crops))
            crops.clear()
    if crops:
        tensors.append(forward(crops))
    return torch.as_tensor(positions), torch.cat(tensors)


def head(kind, width, settings):
    if kind == "linear":
        return nn.Linear(width, 1)
    hidden = settings["mlp_hidden_width"]
    return nn.Sequential(nn.Linear(width, hidden), nn.ReLU(), nn.Linear(hidden, 1))


def optimizer_for(model, settings):
    return torch.optim.AdamW(model.parameters(), lr=settings["learning_rate"],
                             weight_decay=settings["weight_decay"], foreach=False, fused=False)


def smoke(features, labels, output, settings):
    for kind in ("linear", "mlp"):
        model = head(kind, features.shape[1], settings).cuda()
        optimizer = optimizer_for(model, settings)
        previous = [p.detach().clone() for p in model.parameters()]
        loss = F.binary_cross_entropy_with_logits(model(features).flatten(), labels)
        loss.backward()
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
        optimizer.step()
        torch.cuda.synchronize()
        assert any(not torch.equal(a, b) for a, b in zip(previous, model.parameters(), strict=True))
        path = output / f"{kind}-smoke.pt"
        torch.save({"head": model.state_dict(), "optimizer": optimizer.state_dict()}, path)
        state = torch.load(path, weights_only=True)
        reload = head(kind, features.shape[1], settings).cuda()
        reload.load_state_dict(state["head"])
        optimizer_for(reload, settings).load_state_dict(state["optimizer"])
        with torch.no_grad():
            torch.testing.assert_close(model(features), reload(features), atol=0, rtol=0)
        print(f"{kind}: finite forward and gradients, optimizer changed weights, checkpoint roundtrip")


def fit(kind, features, rows, settings, output, provenance):
    torch.manual_seed(settings["seed"])
    perm = torch.Generator().manual_seed(settings["seed"])
    labels = torch.from_numpy(rows.open_target.to_numpy().astype(np.float32)).cuda()
    clean = ~rows.flag_any
    train = torch.from_numpy(np.flatnonzero(clean & rows.split.eq("train")))
    val = torch.from_numpy(np.flatnonzero(clean & rows.split.eq("val") & rows.skill.str.contains("open door|close door")))
    features = features.cuda()
    model = head(kind, features.shape[1], settings).cuda()
    optimizer = optimizer_for(model, settings)
    positives = labels[train].sum()
    pos_weight = (len(train) - positives) / positives
    if not 0 < positives < len(train) or labels[val].unique().numel() != 2:
        raise ValueError("Training and validation need both classes")
    best, stale, curves = -1, 0, []
    path = output / f"{kind}.pt"
    for epoch in range(1, settings["epochs"] + 1):
        model.train()
        total = 0.0
        for batch in train[torch.randperm(len(train), generator=perm)].split(settings["head_batch_size"]):
            optimizer.zero_grad(set_to_none=True)
            loss = F.binary_cross_entropy_with_logits(model(features[batch]).flatten(), labels[batch],
                                                      pos_weight=pos_weight)
            loss.backward()
            optimizer.step()
            total += loss.item() * len(batch)
        model.eval()
        with torch.no_grad():
            prediction = model(features[val]).flatten() >= 0
            truth = labels[val].bool()
            score = float((prediction[truth].float().mean() + (~prediction[~truth]).float().mean()) / 2)
        curves.append({"epoch": epoch, "train_loss": total / len(train), "val_door_skill_balanced_accuracy": score})
        print(kind, curves[-1])
        if score > best:
            best, stale = score, 0
            torch.save({"kind": kind, "input_width": features.shape[1], "epoch": epoch,
                        "head": model.state_dict(), "settings": settings, "encoder": provenance,
                        "positive_weight": pos_weight.item()}, path)
        else:
            stale += 1
            if stale >= settings["patience"]:
                break
    pd.DataFrame(curves).to_csv(output / f"{kind}_curves.csv", index=False)
    model.load_state_dict(torch.load(path, weights_only=True)["head"])
    with torch.no_grad():
        return torch.cat([model(chunk).flatten().sigmoid().cpu() for chunk in features.split(1024)]).numpy()


def main(args):
    args.output.mkdir()
    settings = read(ROOT / "config.json")
    torch.manual_seed(settings["seed"])
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    manifest = read(args.dataset / "manifest.json")
    table = args.dataset / "frames.parquet"
    if sha(table) != manifest["frame_table_sha256"]:
        raise ValueError("Dataset manifest and frame table disagree")
    if sha(VIDEO) != manifest["input_sha256"][str(VIDEO.relative_to(PILOT))]:
        raise ValueError("Original RGB video changed after crop validation")
    rows = pd.read_parquet(table)
    visible = rows[rows.has_crop & ~rows.flag_not_in_view]
    model, processor, provenance = encoder_from(args.snapshot)
    provenance["dataset_sha256"] = sha(args.dataset / "manifest.json")
    if args.smoke:
        eligible = visible.loc[~visible.flag_any & visible.split.eq("train")]
        selected = eligible.groupby("open_target").head(2)
    else:
        if args.smoke_record is None or read(args.smoke_record) != provenance:
            raise ValueError("A successful smoke with identical encoder, dataset and GPU environment is required")
        selected = visible
    ids, features = encode(selected, model, processor, settings["encoder_batch_size"])
    del model
    assert len(ids) == len(selected) and set(ids.tolist()) == set(selected.index)
    rows = rows.loc[ids.numpy()].reset_index(drop=True)
    if args.smoke:
        smoke(features.cuda(), torch.from_numpy(rows.open_target.to_numpy().astype(np.float32)).cuda(),
              args.output, settings)
        write_json(args.output / "cuda-smoke-passed.json", provenance)
        return
    write_json(args.output / "encoder.json", provenance)
    write_json(args.output / "training_config.json", settings)
    torch.save({"embedding": features, "episode_index": torch.tensor(rows.episode_index.to_numpy()),
                "frame_index": torch.tensor(rows.frame_index.to_numpy())}, args.output / "features.pt")
    scores = rows[["episode_index", "frame_index"]].copy()
    for kind in ("linear", "mlp"):
        scores[kind] = fit(kind, features, rows, settings, args.output, provenance)
    scores_file = args.output / "scores.parquet"
    scores.loc[~rows.split.eq("train")].to_parquet(scores_file, index=False)
    evaluate(args.dataset, args.output / "evaluation", scores_file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--smoke-record", type=Path)
    main(parser.parse_args())
