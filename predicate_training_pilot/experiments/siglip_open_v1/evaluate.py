"""Evaluate baseline and optional SigLIP scores on matched episode and frame slices."""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from dataset import PILOT, ROOT, read
from phase_baselines import b3_predict, skill_features

sys.path.insert(0, str(PILOT / "training"))
from data import TARGETS, load_pilot
from report import binary_metrics, event_report, plt, write_json


def baseline_scores(rows):
    ann_dir = PILOT / "data/demos/annotations/task-0008"
    params = read(PILOT / "evidence/design_audit/phase_baselines.json")["v1"]
    train = rows.loc[rows.split.eq("train")]
    assert sorted(train.episode_index.unique()) == sorted(params["train_episodes"])
    assert sorted(rows.loc[rows.split.eq("test"), "episode_index"].unique()) == sorted(params["test_episodes"])
    a, b = params["fitted"]["B1_window_s"]
    t = rows.frame_index / 30
    scores = pd.DataFrame({"majority": float(train.open_target.mean()),
                           "elapsed_time": ((t >= a) & (t < b)).astype(float)}, index=rows.index)
    for _, g in rows.groupby("episode_index"):
        ann = read(ann_dir / f"episode_{g.raw_episode_id.iloc[0]:08d}.json")
        frames = g.frame_index.to_numpy()
        scores.loc[g.index, "task_phase"] = b3_predict(
            skill_features(ann, frames), frames, *params["fitted"]["B3_p_open_p_close"]).astype(float)

    cnn = PILOT / "training/runs/qc-cpu-verification.FNN4wQ/evaluation"
    for split, old_split in (("val", "validation"), ("test", "test")):
        g = rows.loc[rows.split.eq(split)]
        old = pd.read_csv(cnn / f"{old_split}_predictions.csv").set_index(["episode_index", "frame_index"])
        old = old.loc[list(zip(g.episode_index, g.frame_index))]
        for key in ("open_target", "raw_row_visual", "flag_any", "flag_not_in_view"):
            assert np.array_equal(old[key], g[key]), key
        scores.loc[g.index, "cnn_cpu"] = old.rgb_open_score_cabinet.to_numpy()
    return scores


def evaluate(data, out, siglip=None):
    out.mkdir()
    settings = read(ROOT / "config.json")
    rows = pd.read_parquet(data / "frames.parquet")
    scores = baseline_scores(rows)
    if siglip is not None:
        learned = pd.read_parquet(siglip).set_index(["episode_index", "frame_index"])
        keys = pd.MultiIndex.from_frame(rows.loc[rows.has_crop & ~rows.flag_not_in_view & ~rows.split.eq("train"),
                                                ["episode_index", "frame_index"]])
        assert learned.index.is_unique and set(learned.index) == set(keys)
        scores = scores.join(learned, on=["episode_index", "frame_index"])

    ds = PILOT / "data/dataset"
    _, _, _, events, _ = load_pilot(ds, PILOT / "evidence/joint_limits.json")
    for split in ("val", "test"):
        mask = rows.split.eq(split)
        g = rows.loc[mask].reset_index(drop=True)
        p = scores.loc[mask].reset_index(drop=True)
        g["visible"] = g.has_crop & ~g.flag_not_in_view
        clean = g.visible & ~g.flag_any
        door = clean & g.skill.str.contains("open door|close door")
        near = (g[["open_frac_left", "open_frac_right"]].max(axis=1) - 0.05).abs()
        near = g.visible & near.le(settings["near_threshold_fraction"])
        thresholds = {method: 0.5 for method in p}
        for method in p:
            assert np.isfinite(p.loc[g.visible, method]).all(), method

        def compare(slice_mask):
            return {method: binary_metrics(g.open_target[slice_mask].to_numpy(),
                                          (p.loc[slice_mask, method] >= thresholds[method]).to_numpy(),
                                          p.loc[slice_mask, method].to_numpy()) for method in p}

        result = {"visible_clean": compare(clean), "door_skill_clean": compare(door),
                  "near_threshold_including_flagged": compare(near),
                  "near_threshold_clean": compare(near & ~g.flag_any),
                  "per_episode": {str(int(ep)): {"visible_clean": compare(clean & g.episode_index.eq(ep)),
                                                "door_skill_clean": compare(door & g.episode_index.eq(ep))}
                                  for ep in g.episode_index.unique()}}
        # Enumerating every ordered episode resample gives the exact empirical bootstrap distribution.
        if split == "test":
            per_ep = [item["door_skill_clean"] for item in result["per_episode"].values()]
            rng = list(itertools.product(range(len(per_ep)), repeat=len(per_ep)))
            summary = {}
            for method in p:
                vals = np.array([item[method]["balanced_accuracy"] for item in per_ep], dtype=float)
                if np.isfinite(vals).all():
                    means = [float(vals[list(sample)].mean()) for sample in rng]
                    summary[method] = {"episode_mean": float(vals.mean()),
                                       "percentile_95": np.quantile(means, [0.025, 0.975]).tolist(),
                                       "per_episode": vals.tolist()}
            result["episode_bootstrap_door_skill_balanced_accuracy"] = summary

        # The existing event evaluator expects one column per target. Only the cabinet column is reported.
        predicted = {method: np.repeat((p[method] >= thresholds[method]).to_numpy()[:, None],
                                       len(TARGETS), axis=1) for method in p}
        transition, matches = event_report(g, events, predicted, settings["transition_window_seconds"])
        result["transitions"] = transition["visible_adjacent_samples"]["cabinet"]
        pd.DataFrame([m for m in matches if m["target"] == "cabinet"]).to_csv(out / f"{split}_events.csv", index=False)
        pd.concat([g, p], axis=1).to_parquet(out / f"{split}_predictions.parquet", index=False)
        write_json(out / f"{split}_metrics.json", result)
        plot(out, split, g, p, result)


def plot(out, split, rows, scores, result):
    fig, axes = plt.subplots(1, len(scores.columns), figsize=(3 * len(scores.columns), 3), squeeze=False)
    for name, ax in zip(scores, axes[0], strict=True):
        conf = np.array(result["door_skill_clean"][name]["confusion_matrix"])
        ax.imshow(conf, cmap="Blues")
        for i, j in itertools.product(range(2), repeat=2):
            ax.text(j, i, str(conf[i, j]), ha="center", va="center",
                    color="white" if conf[i, j] > conf.max() / 2 else "black")
        ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["closed", "open"], yticklabels=["closed", "open"],
               xlabel="Predicted", ylabel="Simulator label", title=name)
    fig.tight_layout()
    fig.savefig(out / f"{split}_door_skill_confusion.png", dpi=140)
    plt.close(fig)
    for ep, g in rows.groupby("episode_index"):
        fig, ax = plt.subplots(figsize=(11, 3))
        ax.step(g.timestamp, g.open_target, color="black", label="simulator", where="post")
        for method in scores:
            ax.plot(g.timestamp, scores.loc[g.index, method].where(g.visible), label=method, alpha=0.65)
        ax.set(xlabel="Episode seconds", ylabel="OPEN score", title=f"Episode {ep}")
        ax.legend(ncol=3)
        fig.tight_layout()
        fig.savefig(out / f"{split}_episode_{ep}.png", dpi=140)
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--siglip", type=Path)
    args = parser.parse_args()
    evaluate(args.dataset, args.output, args.siglip)
