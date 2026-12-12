"""Evaluate learned heads, zero-shot SigLIP, and non-visual baselines on val / test_episode / test_heldout_task.

Only rows with label in {0,1} are scored. Learned/zero-shot thresholds come from train.py (heads: 0.5; zero-shot:
calibrated on val). Non-visual baselines use ONLY t_seconds / phase_name (never model inputs) and are fit on
labelled train rows:
  majority            : constant train positive rate; predicts the train majority class.
  elapsed_time        : P(label=1 | t_seconds bin), 20 train-quantile bins; threshold maximising train bal. acc.
  elapsed_time_norm   : same on t_seconds / max t_seconds of the episode in the table (uses the evaluated
                        episode's own length -> mildly privileged; reported for completeness).
  phase_lookup        : P(label=1 | phase_name) on train; phases unseen in train fall back to the train prior
                        (coverage reported per split: it cannot transfer to tasks whose phase names differ).
Episode-level bootstrap: resample (task_id, episode_id) units with replacement, B resamples, 95% percentile CI.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import auroc, best_threshold, binary_metrics, load_samples, read_json, sha256_file, write_json

EVAL_SPLITS = ("val", "test_episode", "test_heldout_task")
LEARNED = ("mlp", "linear", "zeroshot_pair", "zeroshot_sigmoid")
BASELINES = ("majority", "elapsed_time", "elapsed_time_norm", "phase_lookup")


def fit_binned(train_vals, train_y, n_bins=20):
    edges = np.unique(np.quantile(train_vals, np.linspace(0, 1, n_bins + 1)))
    prior = float(train_y.mean())
    nb = max(1, len(edges) - 1)
    to_bin = lambda v: np.clip(np.searchsorted(edges, v, side="right") - 1, 0, nb - 1)  # noqa: E731
    rates = pd.Series(train_y).groupby(to_bin(train_vals)).mean()

    def lookup(v):
        return rates.reindex(to_bin(v)).fillna(prior).to_numpy()

    return lookup, {"bin_edges": edges.tolist()}


def baselines(df):
    tr = df[(df.split == "train") & (df.label >= 0)]
    ytr = tr.label.to_numpy()
    prior = float(ytr.mean())
    scores, info = pd.DataFrame(index=df.index), {}
    scores["majority"] = prior
    info["majority"] = {"train_positive_rate": prior, "predicts": int(prior >= 0.5),
                        "threshold": 0.5 if prior >= 0.5 else 1.0 + 1e-9}
    # majority must predict the majority class: score >= thr holds iff prior >= 0.5
    ep_max = df.groupby(["task_id", "episode_id"]).t_seconds.transform("max").replace(0, np.nan)
    df_norm = (df.t_seconds / ep_max).fillna(0.0)
    for name, col in (("elapsed_time", df.t_seconds.to_numpy()), ("elapsed_time_norm", df_norm.to_numpy())):
        trv = col[df.index.get_indexer(tr.index)]
        lookup, meta = fit_binned(trv, ytr)
        scores[name] = lookup(col)
        thr, tb = best_threshold(ytr, scores.loc[tr.index, name].to_numpy())
        info[name] = {**meta, "threshold": thr, "train_balanced_accuracy": tb}
    rates = tr.groupby("phase_name").label.mean()
    scores["phase_lookup"] = df.phase_name.map(rates).fillna(prior).to_numpy()
    thr, tb = best_threshold(ytr, scores.loc[tr.index, "phase_lookup"].to_numpy())
    info["phase_lookup"] = {"threshold": thr, "train_balanced_accuracy": tb, "train_phases": rates.to_dict(),
                            "unseen_phase_fallback": prior}
    return scores, info


def metrics_for(y, s, thr):
    ok = np.isfinite(s)
    m = binary_metrics(y[ok], s[ok] >= thr, s[ok])
    m["n_without_score"] = int((~ok).sum())
    m["threshold"] = thr
    return m


def bootstrap(units, y, s, thr, B, seed):
    """Episode-level bootstrap of balanced accuracy and AUROC."""
    ok = np.isfinite(s)
    units, y, s = units[ok], y[ok], s[ok]
    uniq = np.unique(units)
    if len(uniq) < 2:
        return {"n_episodes": int(len(uniq)), "note": "fewer than 2 episodes: CI undefined"}
    groups = [np.flatnonzero(units == u) for u in uniq]
    rng = np.random.default_rng(seed)
    bacc, auc = [], []
    for _ in range(B):
        idx = np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))])
        m = binary_metrics(y[idx], s[idx] >= thr)
        bacc.append(m["balanced_accuracy"]); auc.append(auroc(y[idx], s[idx]))
    q = lambda v: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] if np.isfinite(v).any() else [None, None]  # noqa: E731
    return {"n_episodes": int(len(uniq)), "B": B, "balanced_accuracy_ci95": q(np.array(bacc)),
            "auroc_ci95": q(np.array(auc)), "undefined_resamples": int(np.isnan(np.array(bacc)).sum())}


def main(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    df = load_samples(a.samples)
    preds = pd.read_parquet(Path(a.run) / "predictions.parquet")
    thresholds = read_json(Path(a.run) / "thresholds.json")
    df = df.merge(preds.drop(columns=["split", "label"]), on="sample_id", how="inner", validate="one_to_one")
    assert len(df) == len(preds), "predictions do not match samples"
    df = df.reset_index(drop=True)
    bscores, binfo = baselines(df)
    for b in BASELINES:
        df[f"score_{b}"] = bscores[b].to_numpy()
        thresholds[b] = binfo[b]["threshold"]
    methods = [m for m in LEARNED + BASELINES if f"score_{m}" in df]
    train_phases = set(binfo["phase_lookup"]["train_phases"])
    res = {"samples": str(Path(a.samples).resolve()), "samples_sha256": sha256_file(a.samples),
           "run": str(Path(a.run).resolve()), "predictions_sha256": sha256_file(Path(a.run) / "predictions.parquet"),
           "thresholds": thresholds, "baseline_fit": binfo, "bootstrap_B": a.bootstrap, "splits": {}}
    for split in EVAL_SPLITS:
        g = df[(df.split == split) & (df.label >= 0)]
        if g.empty:
            res["splits"][split] = {"note": "no labelled rows in this split"}
            continue
        y = g.label.to_numpy()
        units = (g.task_id.astype(str) + ":" + g.episode_id.astype(str)).to_numpy()
        sr = {"n": int(len(g)), "n_pos": int(y.sum()), "n_neg": int(len(y) - y.sum()),
              "n_episodes": int(len(np.unique(units))), "tasks": sorted(g.task_name.unique().tolist()),
              "phase_coverage_in_train": float(g.phase_name.isin(train_phases).mean()),
              "unknown_label_rows_excluded": int(((df.split == split) & (df.label < 0)).sum()), "methods": {}}
        for m in methods:
            s = g[f"score_{m}"].to_numpy(dtype=float)
            r = metrics_for(y, s, thresholds[m])
            r["bootstrap"] = bootstrap(units, y, s, thresholds[m], a.bootstrap, a.seed)
            r["per_task"] = {k: metrics_for(gg.label.to_numpy(), gg[f"score_{m}"].to_numpy(float), thresholds[m])
                             for k, gg in g.groupby("task_name")}
            r["per_object_category"] = {k: metrics_for(gg.label.to_numpy(), gg[f"score_{m}"].to_numpy(float),
                                                       thresholds[m]) for k, gg in g.groupby("object_category")}
            sr["methods"][m] = r
        res["splits"][split] = sr
    write_json(out / "metrics.json", res)
    (out / "metrics.md").write_text(markdown(res, methods))
    print((out / "metrics.md").read_text())


def fmt(v):
    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.3f}"


def markdown(res, methods):
    lines = [f"# verifier_v2 evaluation\n", f"samples: `{res['samples']}` (sha256 `{res['samples_sha256'][:12]}`)  ",
             f"run: `{res['run']}`\n",
             "Thresholds: heads 0.5 (class-weighted BCE); zero-shot calibrated on val; baselines fit on train. "
             "Baselines use only t_seconds / phase_name. CI = episode-level bootstrap 95% percentile.\n"]
    for split, sr in res["splits"].items():
        lines.append(f"\n## {split}\n")
        if "methods" not in sr:
            lines.append(sr["note"] + "\n")
            continue
        lines.append(f"n={sr['n']} (pos {sr['n_pos']} / neg {sr['n_neg']}), episodes={sr['n_episodes']}, "
                     f"tasks={', '.join(sr['tasks'])}; label -1 excluded: {sr['unknown_label_rows_excluded']}; "
                     f"phase names seen in train: {sr['phase_coverage_in_train']:.1%}\n")
        lines.append("| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | F1 | TN/FP/FN/TP |")
        lines.append("|---|---:|---|---:|---|---:|---:|---:|---|")
        for m in methods:
            r = sr["methods"][m]
            b = r["bootstrap"]
            ci = lambda k: ("[" + ", ".join(fmt(x) for x in b[k]) + "]") if k in b else "–"  # noqa: E731
            c = r["confusion"]
            lines.append(f"| {m} | {fmt(r['balanced_accuracy'])} | {ci('balanced_accuracy_ci95')} | "
                         f"{fmt(r.get('auroc'))} | {ci('auroc_ci95')} | {fmt(r['precision'])} | {fmt(r['recall'])} | "
                         f"{fmt(r['f1'])} | {c['tn']}/{c['fp']}/{c['fn']}/{c['tp']} |")
        if True:  # per-task / per-category breakdowns
            lines.append("\nPer task (balanced accuracy / AUROC):\n")
            keys = sorted(sr["methods"][methods[0]]["per_task"])
            lines.append("| method | " + " | ".join(keys) + " |")
            lines.append("|---|" + "---|" * len(keys))
            for m in methods:
                pt = sr["methods"][m]["per_task"]
                lines.append(f"| {m} | " + " | ".join(f"{fmt(pt[k]['balanced_accuracy'])} / {fmt(pt[k].get('auroc'))}"
                                                     for k in keys) + " |")
            lines.append("\nPer object category (balanced accuracy / AUROC):\n")
            keys = sorted(sr["methods"][methods[0]]["per_object_category"])
            lines.append("| method | " + " | ".join(keys) + " |")
            lines.append("|---|" + "---|" * len(keys))
            for m in methods:
                pt = sr["methods"][m]["per_object_category"]
                lines.append(f"| {m} | " + " | ".join(f"{fmt(pt[k]['balanced_accuracy'])} / {fmt(pt[k].get('auroc'))}"
                                                     for k in keys) + " |")
    lines.append("\nNotes: phase_lookup falls back to the train prior for phase names never seen in train, so on "
                 "test_heldout_task it degrades toward majority if the held-out task's phase names differ. "
                 "elapsed_time_norm divides by the evaluated episode's own maximum t_seconds.\n")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--samples", type=Path, required=True)
    ap.add_argument("--run", type=Path, required=True, help="train.py output dir (predictions + thresholds)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    main(ap.parse_args())
