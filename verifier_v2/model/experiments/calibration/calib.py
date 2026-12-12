"""Per-episode relative calibration on existing LOTO OOF logits (PROTOCOL.md). CPU, numpy/pandas only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[2]
V3 = V2 / "model/experiments/v3_joint"
DET = V2 / "grounding/loto_detector/oof_det"
CID = "A_mlp256_do0.5_wd0.01_ep20"
KEY = ["source", "task_id", "episode_id", "args", "predicate"]
KS = (1, 3, 5, 10, 20)


def load_logits(kind):
    idx = pd.read_parquet(V3 / "pred_index.parquet")
    d = V3 / "oof_preds" if kind == "oracle" else DET
    s = np.full(len(idx), np.nan); task = idx.task_id.to_numpy()
    for t in np.unique(task):
        m = np.flatnonzero(task == t); a = np.load(d / f"{CID}__task{t}.npy"); assert len(a) == len(m); s[m] = a
    assert np.isfinite(s).all()
    assert not idx.split.eq("test_heldout_task").any()
    idx["s"] = s
    return idx


def calibrate(df, seq_cols, order_col, score="s"):
    """Return dict method -> calibrated score array aligned to df.index (causal within sequence)."""
    df = df.sort_values(seq_cols + [order_col])
    g = df.groupby(seq_cols, sort=False)[score]
    s = df[score]
    out = {"a_global": s}
    n = g.cumcount() + 1
    for K in KS:
        # causal median of the first min(n, K) frames
        def startmed(x, K=K):
            v = x.to_numpy(); r = np.empty(len(v))
            for i in range(len(v)):
                r[i] = np.median(v[:min(i + 1, K)])
            return pd.Series(r, index=x.index)
        out[f"b_start_K{K}"] = s - g.transform(startmed)
    mean = g.transform(lambda x: x.expanding().mean()); std = g.transform(lambda x: x.expanding().std(ddof=0))
    out["c1_zscore"] = (s - mean) / np.maximum(std.fillna(0), 0.5)
    def crank(x):
        v = x.to_numpy(); r = np.empty(len(v))
        for i in range(len(v)):
            r[i] = (v[:i + 1] < v[i]).mean()
        return pd.Series(r, index=x.index)
    out["c2_rank"] = g.transform(crank)
    out["d_runmin"] = s - g.transform(lambda x: x.cummin())
    out["e_mix_K5"] = 0.5 * s + 0.5 * out["b_start_K5"]
    return {k: v.reindex(df.index).loc[df.index].sort_index() for k, v in out.items()}


def bacc(y, p):
    tp = (p & y).sum(); tn = (~p & ~y).sum(); P = y.sum(); N = (~y).sum()
    return 0.5 * (tp / P + tn / N)


def auroc(y, s):
    r = pd.Series(s).rank().to_numpy(); P = y.sum(); N = len(y) - P
    if P == 0 or N == 0: return np.nan
    return (r[y].sum() - P * (P + 1) / 2) / (P * N)


def macro_curve(y, s, tk, cands):
    """mean over tasks (with both classes) of BA at each candidate threshold (pred = s >= thr)."""
    cur = []
    for t in np.unique(tk):
        f = tk == t
        if y[f].all() or (~y[f]).all(): continue
        pos, neg = np.sort(s[f & y]), np.sort(s[f & ~y])
        tpr = 1 - np.searchsorted(pos, cands, "left") / len(pos); tnr = np.searchsorted(neg, cands, "left") / len(neg)
        cur.append((tpr + tnr) / 2)
    return np.mean(cur, 0)


def cands_of(s):
    q = np.unique(np.quantile(s, np.linspace(0, 1, 801)))
    return q


def nested_eval(y, s, tk, prior_constraint=False):
    per = {}
    for t in np.unique(tk):
        f = tk == t
        if y[f].all() or (~y[f]).all(): continue
        o = ~f
        c = cands_of(s[o]); m = macro_curve(y[o], s[o], tk[o], c)
        if prior_constraint:
            srt = np.sort(s[o]); ppr = 1 - np.searchsorted(srt, c, "left") / len(srt); pr = y[o].mean()
            ok = (ppr >= .5 * pr) & (ppr <= 2 * pr)
            if ok.any(): m = np.where(ok, m, -1)
        thr = c[int(np.argmax(m))]
        per[int(t)] = {"bacc": float(bacc(y[f], s[f] >= thr)), "auroc": float(auroc(y[f], s[f])), "thr": float(thr),
                       "n": int(f.sum()), "n_pos": int(y[f].sum())}
    return per


def summarize(per):
    return {"mean_fold_bacc": float(np.mean([v["bacc"] for v in per.values()])),
            "mean_fold_auroc": float(np.nanmean([v["auroc"] for v in per.values()])), "n_folds": len(per)}


def run(kind):
    idx = load_logits(kind)
    cal = calibrate(idx, KEY, "frame")
    sel = json.loads((V3 / "selection.json").read_text())
    res = {"kind": kind, "config": CID, "predicates": {}}
    u = idx.usable.to_numpy() & (idx.label.to_numpy() >= 0)
    for p in sorted(idx.predicate.unique()):
        m = u & (idx.predicate == p).to_numpy()
        y = idx.label.to_numpy()[m].astype(bool); tk = idx.task_id.to_numpy()[m]
        R = {"methods": {}, "baselines": {}}
        el = sel["baselines_loto"][p]["elapsed_time_norm"]
        R["baselines"]["elapsed_time_norm"] = {"mean_fold_bacc": el["mean_fold_bacc"], "mean_fold_auroc": el["mean_fold_auroc"],
                                               "per_fold": {int(k): v["bacc"] for k, v in el["per_fold"].items()}}
        s0 = cal["a_global"].to_numpy()[m]
        for name, thr in (("a_global_v3_pooled_thr", sel["selected"]["thresholds_logit"][p]),):
            per = {int(t): float(bacc(y[tk == t], s0[tk == t] >= thr)) for t in np.unique(tk)
                   if 0 < y[tk == t].mean() < 1}
            R["baselines"][name] = {"mean_fold_bacc": float(np.mean(list(per.values()))), "per_fold": per, "thr": thr}
        pers = {}
        for meth, arr in cal.items():
            s = arr.to_numpy()[m]
            per = nested_eval(y, s, tk); pers[meth] = per
            R["methods"][meth] = {**summarize(per), "pooled_auroc": float(auroc(y, s)),
                                  "per_fold": {t: round(v["bacc"], 4) for t, v in per.items()}}
        sens = nested_eval(y, s0, tk, prior_constraint=True)
        R["baselines"]["a_global_nested_prior_constraint"] = summarize(sens)
        # nested method selection: for left-out T choose method by mean fold BA over the other folds
        folds = sorted(pers["a_global"])
        nested = {}
        for t in folds:
            best = max(cal, key=lambda k: (np.mean([pers[k][u]["bacc"] for u in folds if u != t and u in pers[k]]), k == "a_global"))
            nested[t] = {"method": best, "bacc": pers[best][t]["bacc"]}
        nb = float(np.mean([v["bacc"] for v in nested.values()]))
        ga = R["methods"]["a_global"]
        ahead = sum(nested[t]["bacc"] > pers["a_global"][t]["bacc"] for t in folds)
        R["nested_selection"] = {"mean_fold_bacc": nb, "per_fold": nested, "gain_vs_global": nb - ga["mean_fold_bacc"],
                                 "folds_ahead_of_global": ahead, "n_folds": len(folds),
                                 "helps": bool(nb - ga["mean_fold_bacc"] >= 0.02 and ahead > len(folds) / 2)}
        full = max(cal, key=lambda k: (R["methods"][k]["mean_fold_bacc"], k == "a_global"))
        c = cands_of(cal[full].to_numpy()[m]); mc = macro_curve(y, cal[full].to_numpy()[m], tk, c)
        R["full_pool_choice"] = {"method": full, "threshold": float(c[int(np.argmax(mc))])}
        res["predicates"][p] = R
    (HERE / f"results_{kind}.json").write_text(json.dumps(res, indent=1))
    return res


def table(res):
    L = [f"### {res['kind']} crops ({res['config']})", "",
         "| predicate | method | mean fold BA (nested thr) | mean fold AUROC | pooled AUROC | per fold BA |", "|---|---|---|---|---|---|"]
    for p, R in res["predicates"].items():
        for k, v in R["methods"].items():
            L.append(f"| {p} | {k} | {v['mean_fold_bacc']:.3f} | {v['mean_fold_auroc']:.3f} | {v['pooled_auroc']:.3f} | "
                     + ", ".join(f"{t}:{b:.2f}" for t, b in v["per_fold"].items()) + " |")
        ns = R["nested_selection"]
        L.append(f"| {p} | **nested selection** | **{ns['mean_fold_bacc']:.3f}** | | | "
                 + ", ".join(f"{t}:{v['method']}" for t, v in ns["per_fold"].items()) + " |")
        for k, v in R["baselines"].items():
            L.append(f"| {p} | baseline {k} | {v['mean_fold_bacc']:.3f} | {v.get('mean_fold_auroc', float('nan')):.3f} | | |")
    return "\n".join(L)


if __name__ == "__main__":
    out = []
    for kind in sys.argv[1:] or ["oracle", "detector"]:
        r = run(kind); out.append(table(r))
        for p, R in r["predicates"].items():
            ns = R["nested_selection"]
            print(kind, p, "global", round(R["methods"]["a_global"]["mean_fold_bacc"], 3), "nested", round(ns["mean_fold_bacc"], 3),
                  "gain", round(ns["gain_vs_global"], 3), "ahead", ns["folds_ahead_of_global"], "/", ns["n_folds"], "helps", ns["helps"],
                  "full choice", R["full_pool_choice"], flush=True)
    (HERE / "results_tables.md").write_text("\n\n".join(out) + "\n")
