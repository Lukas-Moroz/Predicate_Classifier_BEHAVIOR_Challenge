"""One-time held-out evaluation of the frozen open_v2 model. See PROTOCOL.md (written first).

  fit          CPU. Refit the selected config on pool & usable rows ONLY, save head, thresholds (primary + strict), elapsed
               lookup. Held-out / test_episode rows are dropped right after loading; their labels are never used.
  verify-pool  CPU plumbing check: score pool tasks through the SAME scoring function used by `final` (no held-out rows).
  final        CPU. Score test_heldout_task + test_episode once. Requires --i-confirm-heldout; refuses a second run.
Run via run.sh (encoder container).
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LOTO = EXP / "open_v2_loto"
sys.path.insert(0, str(LOTO))
import open_v2_patch as P  # noqa: E402,F401  (applies the open_v2 patches to loto_v3)
import loto_v3 as L  # noqa: E402

PRIMARY_THR = -1.0298852920532227          # PROTOCOL.md (open_v2_loto selection.json, selected thresholds_logit.open)
ELAPSED_PRIMARY_THR = 0.5373558118899734   # PROTOCOL.md (selection.json baselines_loto.open.elapsed_time_norm)
CID = "C_mlp256_do0.5_wd0.01_ep20"
NEW_SCENE = [82, 83, 86]
NOT_CLEAN = [11]
FIT = HERE / "fit"
FINAL = HERE / "final"


def log(*a):
    print(f"[{time.strftime('%F %T')}]", *a, flush=True)


def load_sel():
    sel = json.loads((LOTO / "selection.json").read_text())
    assert sel["selected"]["config_id"] == CID and not sel.get("smoke")
    assert abs(sel["selected"]["thresholds_logit"]["open"] - PRIMARY_THR) < 1e-12
    assert abs(sel["baselines_loto"]["open"]["elapsed_time_norm"]["pooled_threshold"] - ELAPSED_PRIMARY_THR) < 1e-12
    return sel


def strict_thresholds():
    """Median over folds of the threshold chosen on the other folds' OOF logits (model and elapsed). Pool rows only."""
    from common import best_threshold
    from evaluate import fit_binned
    idx = pd.read_parquet(LOTO / "pred_index.parquet")
    assert not idx.split.isin(["test_heldout_task", "test_episode"]).any()
    recs = {}
    for line in (LOTO / "oof_results.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r["config_id"] == CID:
                recs[r["task_id"]] = r
    s = np.full(len(idx), np.nan)
    task = idx.task_id.to_numpy()
    for t in np.unique(task):
        sel = np.flatnonzero(task == t)
        a = np.load(LOTO / "oof_preds" / recs[int(t)]["oof_file"])
        assert len(a) == len(sel)
        s[sel] = a
    u = idx.usable.to_numpy() & (idx.predicate == "open").to_numpy()
    g = idx[u].reset_index(drop=True); su = s[u]; y = g.label.to_numpy().astype(int); tk = g.task_id.to_numpy()
    tn = g.t_norm.to_numpy(); tgt = (g.role == "target").to_numpy()
    el = np.full(len(g), np.nan)
    for t in np.unique(tk):
        lk, _ = fit_binned(tn[(tk != t) & tgt], y[(tk != t) & tgt]); el[tk == t] = lk(tn[tk == t])
    m_thr = [best_threshold(y[tk != t], su[tk != t])[0] for t in np.unique(tk)]
    e_thr = [best_threshold(y[tk != t], el[tk != t])[0] for t in np.unique(tk)]
    pooled_m, _ = best_threshold(y, su)
    assert abs(pooled_m - PRIMARY_THR) < 1e-6, (pooled_m, PRIMARY_THR)   # reproduces the selection threshold
    return {"model_primary": PRIMARY_THR, "model_strict_median": float(np.median(m_thr)),
            "model_per_fold": {int(t): float(v) for t, v in zip(np.unique(tk), m_thr)},
            "elapsed_primary": ELAPSED_PRIMARY_THR, "elapsed_strict_median": float(np.median(e_thr)),
            "elapsed_per_fold": {int(t): float(v) for t, v in zip(np.unique(tk), e_thr)}}


def load(threads):
    import torch
    from common import set_determinism
    torch.set_num_threads(threads)
    det = set_determinism(L.FIXED["seed"], "strict")
    df, X, zs, meta = L.load_data(L.parse_sources(L.DEFAULT_SOURCES))
    return df, X, meta, det


def cmd_fit(a):
    import torch
    from common import runtime_info, write_json
    from evaluate import fit_binned
    sel = load_sel()
    if (FIT / "head.pt").exists():
        raise SystemExit("fit/head.pt exists; the refit is done once")
    FIT.mkdir(exist_ok=True)
    thr = strict_thresholds()
    df, X, meta, det = load(a.threads)
    assert meta["heldout_task_by_predicate"]["open"] == sorted(NOT_CLEAN + NEW_SCENE), meta["heldout_task_by_predicate"]
    fitm = (df.pool & df.usable).to_numpy()
    assert not df.loc[fitm, "split"].isin(["test_heldout_task", "test_episode"]).any()
    assert not df.loc[fitm, "task_id"].isin(NOT_CLEAN + NEW_SCENE).any()
    cfg = sel["selected"]["config"]
    y = torch.tensor(np.where(fitm, df.label.clip(lower=0).to_numpy(), 0))  # held-out labels zeroed, never used
    tr = torch.from_numpy(np.flatnonzero(fitm))
    t0 = time.time()
    _, model, info = L.fit_predict(cfg, X[cfg["input"]], y, tr, tr[:1])
    log(f"refit {CID} on {len(tr)} pool rows in {time.time() - t0:.1f}s")
    pool = df[fitm & (df.role == "target").to_numpy()]
    _, binfo = fit_binned(pool.t_norm.to_numpy(), pool.label.to_numpy())
    torch.save({"config": cfg, "fixed": L.FIXED, "state_dict": model.state_dict(), "train_rows": int(len(tr)),
                "info": {k: v for k, v in info.items() if k != "snapshots"}, "sources": meta["sources"]}, FIT / "head.pt")
    write_json(FIT / "thresholds.json", thr)
    write_json(FIT / "fit_meta.json", {"config_id": CID, "train_rows": int(len(tr)), "train_pos": info["train_pos"],
                                        "elapsed_bins": binfo, "determinism": det, "runtime": runtime_info(),
                                        "heldout_tasks": meta["heldout_task_by_predicate"]})
    log("wrote fit/head.pt, thresholds.json, fit_meta.json")


def score_all(df, X, thr):
    """Model logits for every row + elapsed lookup fitted on pool target rows. Uses pool labels only."""
    import torch
    from evaluate import fit_binned
    from train import make_head, predict
    ck = torch.load(FIT / "head.pt", map_location="cpu", weights_only=False)
    cfg = ck["config"]
    model = make_head("linear" if cfg["head"] == "linear" else "mlp", X[cfg["input"]].shape[1],
                      {"hidden": cfg["hidden"], "dropout": cfg["dropout"]})
    model.load_state_dict(ck["state_dict"])
    df = df.copy()
    df["score_model"] = predict(model, X[cfg["input"]], "cpu").numpy()
    fitm = (df.pool & df.usable).to_numpy()
    pool = df[fitm & (df.role == "target").to_numpy()]
    lookup, _ = fit_binned(pool.t_norm.to_numpy(), pool.label.to_numpy())
    df["score_elapsed"] = lookup(df.t_norm.to_numpy())
    return df


def evaluate_rows(g, thr, B):
    """Per task and pooled: model and elapsed at primary and strict thresholds, AUROC, bootstrap."""
    from evaluate import bootstrap, metrics_for
    units = (g.task_id.astype(str) + ":" + g.episode_id.astype(str)).to_numpy()
    y = g.label.to_numpy().astype(int)
    out = {"n": int(len(g)), "n_pos": int(y.sum()), "n_episodes": int(len(np.unique(units))), "methods": {}}
    for name, col, tp, ts in (("model", "score_model", thr["model_primary"], thr["model_strict_median"]),
                              ("elapsed", "score_elapsed", thr["elapsed_primary"], thr["elapsed_strict_median"])):
        s = g[col].to_numpy(float)
        r = {"primary": metrics_for(y, s, tp), "strict": metrics_for(y, s, ts)}
        if B:
            r["bootstrap_primary"] = bootstrap(units, y, s, tp, B, 0)
        out["methods"][name] = r
    return out


def report(df, thr, tasks_by_group, B):
    res = {}
    for group, (split, tasks, filt) in tasks_by_group.items():
        base = df[(df.split == split).to_numpy() & (df.predicate == "open").to_numpy() & (df.label >= 0).to_numpy()]
        if tasks is not None:
            base = base[base.task_id.isin(tasks)]
        sub = base[base.usable] if filt else base
        r = {"pooled": evaluate_rows(sub, thr, B), "per_task": {}}
        for t, gt in sub.groupby("task_id"):
            r["per_task"][int(t)] = evaluate_rows(gt, thr, 0) | {"task_name": gt.task_name.iloc[0], "scene": gt.scene.iloc[0]}
        res[group] = r
    return res


def verdict(r, mode):
    pt = r["per_task"]
    bm = [pt[t]["methods"]["model"][mode]["balanced_accuracy"] for t in pt]
    be = [pt[t]["methods"]["elapsed"][mode]["balanced_accuracy"] for t in pt]
    ahead = sum(m > e for m, e in zip(bm, be)); need = math.ceil(0.8 * len(pt))
    gap = float(np.mean(bm) - np.mean(be))
    return {"mean_task_bacc_model": float(np.mean(bm)), "mean_task_bacc_elapsed": float(np.mean(be)), "gap": gap,
            "ahead": int(ahead), "tasks": len(pt), "need": need, "verified": bool(gap >= 0.05 and ahead >= need)}


def write_md(res, path, title):
    from evaluate import fmt
    L_ = [f"# {title}\n", "Model `C_mlp256_do0.5_wd0.01_ep20` refit on the open_v2 pool; thresholds fixed in PROTOCOL.md.\n"]
    for group, r in res.items():
        if group == "verdict":
            continue
        L_.append(f"\n## {group}\n")
        L_.append("| task | scene | n (pos) | eps | model bacc (primary) | model bacc (strict) | model AUROC | elapsed bacc (primary) | elapsed bacc (strict) | elapsed AUROC |")
        L_.append("|---|---|---|---|---|---|---|---|---|---|")
        rows = [(str(t), v) for t, v in r["per_task"].items()] + [("POOLED", r["pooled"])]
        for t, v in rows:
            m, e = v["methods"]["model"], v["methods"]["elapsed"]
            L_.append(f"| {t} {v.get('task_name', '')} | {v.get('scene', '')} | {v['n']} ({v['n_pos']}) | {v['n_episodes']} | "
                      f"{fmt(m['primary']['balanced_accuracy'])} | {fmt(m['strict']['balanced_accuracy'])} | "
                      f"{fmt(m['primary'].get('auroc'))} | {fmt(e['primary']['balanced_accuracy'])} | "
                      f"{fmt(e['strict']['balanced_accuracy'])} | {fmt(e['primary'].get('auroc'))} |")
        b = r["pooled"]["methods"]["model"].get("bootstrap_primary")
        if b:
            L_.append(f"\nPooled model bootstrap 95% CI (episode-level): bacc {b.get('balanced_accuracy_ci95')}, AUROC {b.get('auroc_ci95')}\n")
    if "verdict" in res:
        L_.append("\n## Pre-registered verdict (new-scene tasks 82/83/86; gap >= 0.05 and ahead on >= ceil(0.8 x tasks))\n")
        L_.append("```json\n" + json.dumps(res["verdict"], indent=1) + "\n```\n")
    path.write_text("\n".join(L_) + "\n")


def cmd_verify_pool(a):
    from common import write_json
    thr = json.loads((FIT / "thresholds.json").read_text())
    df, X, meta, _ = load(a.threads)
    keep = (df.pool).to_numpy()                     # pool rows only: held-out labels never enter
    dfp = score_all(df, X, thr)[keep]
    dfp = dfp.assign(split="test_heldout_task")    # route pool rows through the exact final code path
    tasks = [2, 25, 64]
    res = report(dfp, thr, {"pool_check_in_sample": ("test_heldout_task", tasks, True)}, a.bootstrap)
    res["verdict"] = verdict(res["pool_check_in_sample"], "primary")
    out = HERE / "verify"; out.mkdir(exist_ok=True)
    write_json(out / "verify_pool.json", res)
    write_md(res, out / "verify_pool.md", "PLUMBING CHECK on pool tasks 2/25/64 (in-sample, NOT a result)")
    log("verify-pool done (in-sample pool rows; plumbing only)")


def cmd_final(a):
    from common import runtime_info, sha256_file, write_json
    if not a.i_confirm_heldout:
        raise SystemExit("held-out evaluation runs once. Pass --i-confirm-heldout.")
    if (FINAL / "STARTED").exists() or (FINAL / "metrics.json").exists():
        raise SystemExit("final already ran or started: the held-out evaluation runs once")
    if not (FIT / "head.pt").exists():
        raise SystemExit("run `fit` first")
    load_sel()
    thr = json.loads((FIT / "thresholds.json").read_text())
    FINAL.mkdir(exist_ok=True)
    (FINAL / "STARTED").write_text(time.strftime("%FT%T") + "\n")
    df, X, meta, det = load(a.threads)
    df = score_all(df, X, thr)
    groups = {"new_scene_82_83_86": ("test_heldout_task", NEW_SCENE, True),
              "new_scene_82_83_86_all_labelled": ("test_heldout_task", NEW_SCENE, False),
              "task11_NOT_CLEAN": ("test_heldout_task", NOT_CLEAN, True),
              "test_episode": ("test_episode", None, True)}
    res = report(df, thr, groups, a.bootstrap)
    res["verdict"] = {"primary": verdict(res["new_scene_82_83_86"], "primary"),
                      "strict_secondary": verdict(res["new_scene_82_83_86"], "strict")}
    res["meta"] = {"thresholds": thr, "head_sha256": sha256_file(FIT / "head.pt"), "determinism": det,
                   "runtime": runtime_info(), "protocol_sha256": sha256_file(HERE / "PROTOCOL.md")}
    m = df[df.split.isin(["test_heldout_task", "test_episode"]) & (df.predicate == "open")]
    m[["sample_id", "split", "task_id", "episode_id", "frame", "label", "flags", "usable", "score_model",
       "score_elapsed"]].to_parquet(FINAL / "predictions.parquet", index=False)
    write_json(FINAL / "metrics.json", res)
    write_md(res, FINAL / "metrics.md", "open_v2 HELD-OUT evaluation (one time)")
    log("wrote final/metrics.json, metrics.md, predictions.parquet")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["fit", "verify-pool", "final"])
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--i-confirm-heldout", action="store_true")
    a = ap.parse_args()
    {"fit": cmd_fit, "verify-pool": cmd_verify_pool, "final": cmd_final}[a.cmd](a)
