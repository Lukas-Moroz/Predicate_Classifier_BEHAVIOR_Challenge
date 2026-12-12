"""Cabinet and door metrics, transition detection, and headless plots."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import DOORS, SOURCE_FPS, TARGET_COLUMNS, TARGETS, TIMESTAMP_TOLERANCE


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def divide(numerator, denominator):
    return float(numerator / denominator) if denominator else None


def binary_metrics(truth, predicted, scores):
    counts = np.bincount(2 * truth.astype(int) + predicted.astype(int), minlength=4)
    tn, fp, fn, tp = counts
    n_pos, n_neg = tp + fn, tn + fp
    recall = divide(tp, n_pos)
    specificity = divide(tn, n_neg)
    auroc = None
    if n_pos and n_neg:
        ranks = pd.Series(scores).rank(method="average").to_numpy()
        auroc = float((ranks[truth].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))
    return {
        "n_frames": len(truth), "n_open": int(n_pos), "n_closed": int(n_neg),
        "accuracy": divide(tp + tn, len(truth)),
        "balanced_accuracy": (recall + specificity) / 2 if n_pos and n_neg else None,
        "precision": divide(tp, tp + fp), "recall": recall, "specificity": specificity,
        "f1": divide(2 * tp, 2 * tp + fp + fn), "auroc": auroc,
        "confusion_matrix": counts.reshape(2, 2).tolist(),
    }


def evaluate(truth, scores, predictions):
    per_door = {door: binary_metrics(truth[:, i], predictions[:, i], scores[:, i])
                for i, door in enumerate(DOORS)}
    scores_to_average = ("accuracy", "balanced_accuracy", "precision", "recall", "f1", "auroc")
    macro = {}
    for metric in scores_to_average:
        defined = [result[metric] for result in per_door.values() if result[metric] is not None]
        macro[metric] = float(np.mean(defined)) if defined else None
    return {
        "cabinet": binary_metrics(truth[:, -1], predictions[:, -1], scores[:, -1]),
        "per_door": per_door, "macro_over_defined_doors": macro,
        "both_doors_correct_accuracy": divide((truth[:, :len(DOORS)] == predictions[:, :len(DOORS)]).all(axis=1).sum(), len(truth)),
    }


PHASE_BINS = 20
DIRECTIONS = ("opening", "closing")


def phase_bin(rows):
    return np.minimum((rows.episode_progress.to_numpy() * PHASE_BINS).astype(int), PHASE_BINS - 1)


def fit_baselines(train_rows):
    truth = train_rows[TARGET_COLUMNS].to_numpy()
    priors = truth.mean(axis=0)
    bins = phase_bin(train_rows)
    phase_rates = np.broadcast_to(priors, (PHASE_BINS, len(TARGETS))).copy()
    for index in np.unique(bins):
        phase_rates[index] = truth[bins == index].mean(axis=0)
    return priors, phase_rates


def comparison_scores(rows, door_scores, baselines):
    priors, phase_rates = baselines
    # The max door score crosses 0.5 exactly when at least one door does.
    return {
        "rgb": np.column_stack((door_scores, door_scores.max(axis=1))),
        "majority": np.broadcast_to(priors, (len(rows), len(TARGETS))),
        "phase": phase_rates[phase_bin(rows)],
    }


def score_predictions(scores, method):
    return scores >= 0.5 if method == "rgb" else scores > 0.5


def event_report(timeline, events, predictions, window):
    # Event scoring retains flagged transition frames. Use adjacent, visible RGB samples.
    summary = {
        target: {
            direction: {
                method: {"raw_events": 0, "visible_events": 0, "predicted": 0, "tp": 0}
                for method in predictions
            } for direction in DIRECTIONS
        } for target in TARGETS
    }
    events_by_episode = {}
    for event in events:
        events_by_episode.setdefault(event["episode_index"], []).append(event)
    event_rows = []
    for episode, indices in timeline.groupby("episode_index").indices.items():
        group = timeline.iloc[indices]
        times = group.timestamp.to_numpy()
        visible = group.visible.to_numpy()
        consecutive = np.diff(group.frame_index.to_numpy()) == SOURCE_FPS // 10
        visible_pairs = visible[1:] & visible[:-1] & consecutive

        for target_index, target in enumerate(TARGETS):
            for direction in DIRECTIONS:
                records = []
                for event in events_by_episode.get(episode, []):
                    if event["target"] != target or event["direction"] != direction:
                        continue
                    right = int(np.searchsorted(times, event["timestamp"] - TIMESTAMP_TOLERANCE))
                    record = {
                        **event,
                        "visible_bracket": bool(event["within_rgb_span"] and 0 < right < len(times)
                                                and visible_pairs[right - 1]),
                    }
                    records.append(record)
                    event_rows.append(record)
                for method, predicted in predictions.items():
                    states = predicted[indices, target_index]
                    flips = (states[1:] != states[:-1]) & (states[1:] == (direction == "opening"))
                    flip_times = times[1:][flips & visible_pairs]
                    counts = summary[target][direction][method]
                    counts["raw_events"] += len(records)
                    counts["predicted"] += len(flip_times)
                    cursor = 0
                    # Match chronologically, one prediction per event and one event per prediction.
                    for record in records:
                        record[f"{method}_matched_time_seconds"] = None
                        if not record["visible_bracket"]:
                            continue
                        counts["visible_events"] += 1
                        time = record["timestamp"]
                        while cursor < len(flip_times) and flip_times[cursor] < time - window - TIMESTAMP_TOLERANCE:
                            cursor += 1
                        if cursor < len(flip_times) and flip_times[cursor] <= time + window + TIMESTAMP_TOLERANCE:
                            record[f"{method}_matched_time_seconds"] = float(flip_times[cursor])
                            counts["tp"] += 1
                            cursor += 1

    for directions in summary.values():
        for methods in directions.values():
            for counts in methods.values():
                tp = counts["tp"]
                fp = counts["predicted"] - tp
                fn = counts["visible_events"] - tp
                counts.update(fp=fp, fn=fn, precision=divide(tp, tp + fp), recall=divide(tp, tp + fn),
                              f1=divide(2 * tp, 2 * tp + fp + fn))
    return {"half_width_seconds": window, "visible_adjacent_samples": summary}, event_rows


def prediction_report(rows, door_scores, baselines, events, window, directory, split):
    timeline = rows.reset_index(drop=True).copy()
    truth = timeline[TARGET_COLUMNS].to_numpy()
    scores = comparison_scores(timeline, door_scores, baselines)
    predictions = {method: score_predictions(values, method) for method, values in scores.items()}

    def compare(mask):
        return {method: evaluate(truth[mask], values[mask], predictions[method][mask])
                for method, values in scores.items()}

    primary = timeline.primary.to_numpy()
    visible = timeline.visible.to_numpy()
    door_skill = timeline.door_skill.to_numpy()
    transitions, event_rows = event_report(timeline, events, predictions, window)
    result = {
        "primary_unflagged": compare(primary),
        "primary_visible": compare(primary & visible),
        "primary_visible_door_skill": compare(primary & visible & door_skill),
        "per_episode_primary": {
            str(episode): compare(primary & timeline.episode_index.eq(episode).to_numpy())
            for episode in timeline.episode_index.unique()
        },
        "transitions": transitions,
    }
    for method, values in scores.items():
        for i, target in enumerate(TARGETS):
            timeline[f"{method}_open_score_{target}"] = values[:, i]
            timeline[f"{method}_pred_open_{target}"] = predictions[method][:, i]

    write_json(directory / f"{split}_metrics.json", result)
    timeline.to_csv(directory / f"{split}_predictions.csv", index=False)
    pd.DataFrame(event_rows).to_csv(directory / f"{split}_transitions.csv", index=False)
    for episode, group in timeline.groupby("episode_index"):
        plot_timeline(group, events, directory / f"{split}_episode_{episode}.png")
    return result


def plot_timeline(group, events, path):
    fig, axes = plt.subplots(len(TARGETS), 1, sharex=True, figsize=(12, 7), layout="constrained")
    timestamp = group.timestamp
    for target, column, ax in zip(TARGETS, TARGET_COLUMNS, axes):
        ax.step(timestamp, group[column], where="post", label="Simulator label", color="black")
        for method, label in (("rgb", "RGB"), ("phase", "Task phase"), ("majority", "Majority")):
            ax.plot(timestamp, group[f"{method}_open_score_{target}"], label=label, alpha=0.8)
        ax.axhline(0.5, color="gray", ls="--", lw=0.7)
        for event in events:
            if event["episode_index"] == group.episode_index.iloc[0] and event["target"] == target \
                    and event["within_rgb_span"]:
                ax.axvline(event["timestamp"], color="tab:orange", alpha=0.6)
        ax.set(ylabel=target.capitalize(), ylim=(-0.06, 1.06))
    axes[0].legend(loc="upper right")
    axes[-1].set_xlabel("Episode time (s)")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_confusion(result, path):
    methods = result["primary_visible_door_skill"]
    fig, axes = plt.subplots(len(methods), len(TARGETS), figsize=(10, 9), layout="constrained")
    for row, (method, metrics) in enumerate(methods.items()):
        for col, target in enumerate(TARGETS):
            target_metrics = metrics["cabinet"] if target == "cabinet" else metrics["per_door"][target]
            ax = axes[row, col]
            matrix = np.array(target_metrics["confusion_matrix"])
            ax.imshow(matrix, cmap="Blues")
            for (i, j), count in np.ndenumerate(matrix):
                ax.text(j, i, str(count), ha="center", va="center",
                        color="white" if count > matrix.max() / 2 else "black")
            ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["Closed", "Open"], yticklabels=["Closed", "Open"],
                   title=f"{method.capitalize()} · {target}", xlabel="Predicted", ylabel="Simulator")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_history(history, path):
    table = pd.DataFrame(history)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    for key, label in (("train_loss", "Train"), ("validation_loss", "Validation")):
        axes[0].plot(table.epoch, table[key], marker="o", label=label)
    axes[0].set(xlabel="Epoch", ylabel="Weighted BCE")
    axes[0].legend()
    for key, label in (("validation_balanced_accuracy", "RGB"), ("majority_balanced_accuracy", "Majority"),
                       ("phase_balanced_accuracy", "Task phase")):
        axes[1].plot(table.epoch, table[key], marker="o", label=label)
    axes[1].set(xlabel="Epoch", ylabel="Cabinet balanced accuracy on validation door skills", ylim=(0, 1.02))
    axes[1].legend()
    fig.savefig(path, dpi=150)
    plt.close(fig)
