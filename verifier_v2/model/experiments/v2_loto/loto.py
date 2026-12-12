"""v2: leave-one-task-out (LOTO) model selection on frozen SigLIP features. Protocol: PROTOCOL.md (fixed, binding).

Subcommands (run inside the encoder SIF; see run.sh):
  run      fit 60 configs x LOTO folds on the selection pool; resumable (one JSON line per (config, fold) in
           oof_results.jsonl, OOF logits in oof_preds/). Parallel over spawned worker processes.
  select   pooled-OOF threshold per config, fold balanced accuracy at that threshold, ranking, tie-break
           -> selection.json. Also LOTO baselines (zero-shot SigLIP, normalized elapsed time).
  final    ONCE: refit the selected config on the whole pool, apply the pooled-OOF threshold, evaluate
           test_episode + test_heldout_task with v1's slices (model/evaluate.py functions) -> final_eval/.

Generic over a LIST of sources (features.pt, samples.parquet); folds are by task_id across all sources. Input
variant B (image only) is valid only if a single predicate is present; otherwise it is skipped and logged.
model/*.py are imported, never edited.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_DIR = HERE.parents[1]
sys.path.insert(0, str(MODEL_DIR))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

V2 = MODEL_DIR.parent
DEFAULT_SOURCES = [f"{MODEL_DIR}/features/9fef69e4b599e892/features.pt::{V2}/train_sets/open_hard/samples.parquet"]
V1_RUN = MODEL_DIR / "runs" / "chain_r1_15683654"
OOF_JSONL = HERE / "oof_results.jsonl"
OOF_DIR = HERE / "oof_preds"
POOL_FILE = HERE / "pool_index.parquet"
SELECTION = HERE / "selection.json"
FINAL = HERE / "final_eval"
EXCLUDE_FLAGS = ["near_occluder"]  # v1 training filter (train.DEFAULT_EXCLUDE_FLAGS), asserted below
FIXED = {"lr": 1e-3, "batch_size": 256, "seed": 0}
TIE_EPS = 0.005
HEAD_RANK = {"linear": 0, "mlp64": 1, "mlp256": 2}


def log(*a):
    print(time.strftime("[%F %T]"), *a, flush=True)


# ------------------------------------------------------------------------------------------------ configs
def all_configs():
    """Complete PROTOCOL.md grid: 3 inputs x (linear 2x2 + MLP 2x2x2x2) = 60."""
    out = []
    for inp in ("A", "B", "C"):
        for wd in (1e-4, 1e-2):
            for ep in (5, 20):
                out.append({"input": inp, "head": "linear", "hidden": None, "dropout": None,
                            "weight_decay": wd, "epochs": ep})
        for h in (64, 256):
            for do in (0.2, 0.5):
                for wd in (1e-4, 1e-2):
                    for ep in (5, 20):
                        out.append({"input": inp, "head": f"mlp{h}", "hidden": h, "dropout": do,
                                    "weight_decay": wd, "epochs": ep})
    for c in out:
        c["id"] = (f"{c['input']}_{c['head']}" + (f"_do{c['dropout']}" if c["dropout"] is not None else "")
                   + f"_wd{c['weight_decay']:g}_ep{c['epochs']}")
    assert len(out) == 60 and len({c["id"] for c in out}) == 60
    return out


# --------------------------------------------------------------------------------------------------- data
def parse_sources(srcs):
    out = []
    for s in srcs:
        f, p = s.split("::")
        out.append((Path(f), Path(p)))
    return out


def load_data(sources, need_inputs=True):
    """Concatenate sources. Returns (df, X dict by input variant, zero-shot arrays, meta)."""
    import torch
    from torch.nn import functional as F

    from common import load_samples, sha256_file
    from train import DEFAULT_EXCLUDE_FLAGS, build_inputs, has_any_flag, zero_shot

    assert list(DEFAULT_EXCLUDE_FLAGS) == EXCLUDE_FLAGS
    dfs, XA, XB, XC, zs_pair, zs_sig, meta = [], [], [], [], [], [], {"sources": []}
    enc_ident = None
    for k, (fp, sp) in enumerate(sources):
        feat = torch.load(fp, map_location="cpu", weights_only=False)
        df = load_samples(sp)
        s_sha = sha256_file(sp)
        if s_sha != feat["data_sha256"]:
            raise ValueError(f"{sp}: sha256 differs from the table {fp} was extracted from")
        df = df.set_index("sample_id").loc[feat["sample_id"]].reset_index()
        assert np.array_equal(df.label.to_numpy(), feat["label"].numpy())
        assert list(df.split) == list(feat["split"])
        extra = sp.with_name("samples_extra.parquet")
        if extra.exists():
            ex = pd.read_parquet(extra, columns=["sample_id", "role"])
            df = df.merge(ex, on="sample_id", how="left", validate="one_to_one")
            if df.role.isna().any():
                raise ValueError(f"{extra}: role missing for some rows")
        else:
            df["role"] = "target"
        df["source"] = k
        ident = {kk: feat["encoder"].get(kk) for kk in ("model_id", "revision", "sha256")}
        if enc_ident is None:
            enc_ident = ident
        elif ident != enc_ident:
            raise ValueError(f"{fp}: encoder identity differs from the first source")
        dfs.append(df)
        pair, sig = zero_shot(feat)
        zs_pair.append(pair); zs_sig.append(sig)
        if need_inputs:
            a = build_inputs(feat)
            i = F.normalize(feat["img_emb"].float(), dim=-1)
            t = F.normalize(feat["txt_emb"].float(), dim=-1)[feat["query_index"]]
            c = F.normalize(feat["counterpart_emb"].float(), dim=-1)[feat["query_index"]]
            s_pos = feat["logit_scale_exp"] * (i * t).sum(1) + feat["logit_bias"]   # as train.zero_shot
            s_neg = feat["logit_scale_exp"] * (i * c).sum(1) + feat["logit_bias"]
            XA.append(a); XB.append(i)
            XC.append(torch.cat([a, s_pos[:, None], s_neg[:, None]], 1))
        meta["sources"].append({"features": str(fp), "features_sha256": sha256_file(fp), "samples": str(sp),
                                "samples_sha256": s_sha, "extra": str(extra) if extra.exists() else None,
                                "rows": int(len(df)), "logit_scale_exp": float(feat["logit_scale_exp"]),
                                "logit_bias": float(feat["logit_bias"])})
    df = pd.concat(dfs, ignore_index=True)
    meta["encoder"] = enc_ident
    df["usable"] = (df.label >= 0).to_numpy() & ~has_any_flag(df["flags"], EXCLUDE_FLAGS)
    heldout_tasks = set(df.loc[df.split == "test_heldout_task", "task_id"])
    df["pool"] = df.split.isin(["train", "val"]).to_numpy() & ~df.task_id.isin(heldout_tasks).to_numpy()
    meta["heldout_tasks"] = sorted(int(t) for t in heldout_tasks)
    meta["predicates"] = sorted(df.predicate.unique())
    meta["input_B_valid"] = len(meta["predicates"]) == 1
    ep_max = df.groupby(["task_id", "episode_id"]).t_seconds.transform("max").replace(0, np.nan)
    df["t_norm"] = (df.t_seconds / ep_max).fillna(0.0)   # identical to evaluate.baselines
    zs = {"zeroshot_pair": np.concatenate(zs_pair), "zeroshot_sigmoid": np.concatenate(zs_sig)}
    X = {}
    if need_inputs:
        X = {"A": torch.cat(XA), "B": torch.cat(XB), "C": torch.cat(XC)}
        if not torch.isfinite(X["C"]).all():
            raise ValueError("input C has non-finite zero-shot logits (missing counterpart template?)")
    return df, X, zs, meta


def folds(df):
    return sorted(int(t) for t in df.loc[df.pool & df.usable, "task_id"].unique())


# ------------------------------------------------------------------------------------------------ fitting
def fit_predict(cfg, x, y, train_idx, pred_idx, snapshot_epochs=()):
    """Fixed-epoch fit (no early stopping) mirroring train.fit's loop; returns (logits on pred_idx, model, info).

    snapshot_epochs: also predict after these epochs (info["snapshots"]). With a constant learning rate and one
    seeded RNG stream, the state after epoch 5 of a 20-epoch run is the same computation as a 5-epoch run
    (predict() consumes no RNG), so ep5 configs are read off their ep20 sibling (checked by `verify-snapshot`)."""
    import torch
    from torch.nn import functional as F

    from train import make_head, make_opt, predict

    hcfg = {"hidden": cfg["hidden"], "dropout": cfg["dropout"], "lr": FIXED["lr"],
            "weight_decay": cfg["weight_decay"]}
    torch.manual_seed(FIXED["seed"])
    gen = torch.Generator().manual_seed(FIXED["seed"])
    model = make_head("linear" if cfg["head"] == "linear" else "mlp", x.shape[1], hcfg)
    opt = make_opt(model, hcfg)
    ytr = y[train_idx].float()
    n_pos = float(ytr.sum()); n_neg = float(len(ytr) - n_pos)
    if n_pos == 0 or n_neg == 0:
        raise ValueError("training rows need both classes")
    pos_weight = torch.tensor(n_neg / n_pos)
    yf = y.float()
    losses, snaps = [], {}
    for epoch in range(1, cfg["epochs"] + 1):
        model.train()
        total = 0.0
        perm = train_idx[torch.randperm(len(train_idx), generator=gen)]
        for b in perm.split(FIXED["batch_size"]):
            opt.zero_grad(set_to_none=True)
            loss = F.binary_cross_entropy_with_logits(model(x[b]).flatten(), yf[b], pos_weight=pos_weight)
            loss.backward()
            opt.step()
            total += float(loss.detach()) * len(b)
        losses.append(total / len(train_idx))
        if epoch in snapshot_epochs:
            snaps[epoch] = (predict(model, x[pred_idx], "cpu").numpy(), list(losses))
    logits = predict(model, x[pred_idx], "cpu").numpy()
    return logits, model, {"pos_weight": float(pos_weight), "train_rows": int(len(train_idx)),
                           "train_pos": int(n_pos), "epoch_train_loss": losses,
                           "snapshots": snaps}


_W = {}


def _worker_init(sources, threads):
    import torch

    from common import set_determinism

    torch.set_num_threads(threads)
    set_determinism(FIXED["seed"], "strict")
    df, X, _, _ = load_data(sources)
    _W.update(df=df, X=X, y=torch.tensor(df.label.clip(lower=0).to_numpy()))


def _job(args):
    import torch

    cfg, task, snap = args
    df, X, y = _W["df"], _W["X"], _W["y"]
    sel = (df.pool & df.usable).to_numpy()
    tr = torch.from_numpy(np.flatnonzero(sel & (df.task_id != task).to_numpy()))
    te = np.flatnonzero(sel & (df.task_id == task).to_numpy())
    t0 = time.time()
    logits, _, info = fit_predict(cfg, X[cfg["input"]], y, tr, torch.from_numpy(te), snapshot_epochs=snap)
    return cfg, task, te, logits, info, time.time() - t0, torch.get_num_threads()


def cmd_run(a):
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from common import auroc, runtime_info

    sources = parse_sources(a.sources)
    OOF_DIR.mkdir(exist_ok=True)
    df, _, _, meta = load_data(sources, need_inputs=False)
    pool = df[df.pool & df.usable]
    idx = pd.DataFrame({"row": pool.index, "sample_id": pool.sample_id, "source": pool.source,
                        "task_id": pool.task_id, "label": pool.label, "role": pool.role, "split": pool.split})
    if POOL_FILE.exists():
        old = pd.read_parquet(POOL_FILE)
        if not old.reset_index(drop=True).equals(idx.reset_index(drop=True)):
            raise ValueError("pool_index.parquet differs from current data: refusing to resume")
    else:
        idx.to_parquet(POOL_FILE, index=False)
    task_folds = folds(df)
    log(f"sources={[str(s) for s in sources]} predicates={meta['predicates']} heldout_tasks={meta['heldout_tasks']}")
    log(f"pool usable rows={len(pool)} (pos {int(pool.label.sum())}); folds (task_id)={task_folds}; "
        f"per-fold rows={pool.groupby('task_id').size().to_dict()}")
    assert not set(meta["heldout_tasks"]) & set(task_folds)
    assert set(pool.split) <= {"train", "val"}
    cfgs = all_configs()
    if not meta["input_B_valid"]:
        log(f"SKIP input B: {len(meta['predicates'])} predicates present ({meta['predicates']}); "
            "image-only input is valid only for a single predicate")
        cfgs = [c for c in cfgs if c["input"] != "B"]
    done = set()
    if OOF_JSONL.exists():
        for line in OOF_JSONL.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if (OOF_DIR / r["oof_file"]).exists():
                    done.add((r["config_id"], r["task_id"]))
    by_id = {c["id"]: c for c in cfgs}
    sib = lambda c: c["id"].replace("_ep20", "_ep5")  # noqa: E731
    jobs = []
    for c in cfgs:
        for t in task_folds:
            if c["epochs"] == 20 and (c["id"], t) not in done:
                jobs.append((c, t, (5,) if (sib(c), t) not in done else ()))
            elif c["epochs"] == 5 and (c["id"], t) not in done and \
                    (c["id"].replace("_ep5", "_ep20"), t) in done:   # sibling already finished: fit directly
                jobs.append((c, t, ()))
    n_remaining = sum(1 for c in cfgs for t in task_folds if (c["id"], t) not in done)
    # most expensive first (load balance)
    jobs.sort(key=lambda j: -(j[0]["epochs"] * (1 + (j[0]["hidden"] or 0) / 16)))
    log(f"jobs total={len(cfgs) * len(task_folds)} done={len(done)} remaining={n_remaining} (as {len(jobs)} fits; ep5 read from ep20 at epoch 5) "
        f"workers={a.workers} threads/worker={a.threads}")
    if a.limit:
        jobs = jobs[:a.limit]
    (HERE / "logs").mkdir(exist_ok=True)
    (HERE / "logs" / f"runtime_{time.strftime('%Y%m%dT%H%M%S')}.json").write_text(
        json.dumps({"runtime": runtime_info(), "meta": meta, "args": vars(a)}, indent=1, default=str))
    ctx = mp.get_context("spawn")
    t0 = time.time()
    # ProcessPoolExecutor raises BrokenProcessPool if a worker dies (multiprocessing.Pool would hang silently)
    with ProcessPoolExecutor(a.workers, mp_context=ctx, initializer=_worker_init,
                             initargs=(sources, a.threads)) as ex, open(OOF_JSONL, "a") as fh:
        futs = [ex.submit(_job, j) for j in jobs]
        for n, fut in enumerate(as_completed(futs), 1):
            cfg, task, te, logits, info, secs, nthr = fut.result()
            snaps = info.pop("snapshots")
            outs = [(cfg, logits, info, None)]
            for ep, (lg, losses) in snaps.items():
                c5 = by_id[cfg["id"].replace("_ep20", f"_ep{ep}")]
                outs.append((c5, lg, {**info, "epoch_train_loss": losses},
                             f"epoch-{ep} snapshot of the {cfg['id']} fit (same seed/data order; constant lr)"))
            y = df.label.to_numpy()[te]
            for c, lg, inf, derived in outs:
                name = f"{c['id']}__task{task}.npy"
                np.save(OOF_DIR / name, lg.astype(np.float32))
                rec = {"config_id": c["id"], "config": c, "task_id": task, "oof_file": name,
                       "n": int(len(te)), "n_pos": int(y.sum()), "auroc": auroc(y, lg),
                       "bacc_at_logit0": _bacc(y, lg >= 0), "seconds": round(secs, 2), "threads": nthr, **inf,
                       "derived_from": derived, "fixed": FIXED, "finished": time.strftime("%FT%T")}
                fh.write(json.dumps(rec) + "\n"); fh.flush(); os.fsync(fh.fileno())
                log(f"[{n}/{len(jobs)}] {c['id']} task{task}: auroc={rec['auroc']:.3f} "
                    f"bacc@0={rec['bacc_at_logit0']:.3f} {secs:.1f}s (elapsed {time.time() - t0:.0f}s)")


def _bacc(y, pred):
    from common import balanced_accuracy

    return balanced_accuracy(y, pred)


def cmd_verify_snapshot(a):
    """Refit a few ep5 configs from scratch (same threads) and compare with their epoch-5 snapshot logits."""
    import torch

    _worker_init(parse_sources(a.sources), a.threads)
    recs = [json.loads(l) for l in OOF_JSONL.read_text().splitlines() if l.strip()]
    derived = [r for r in recs if r.get("derived_from")]
    want = ["A_linear_wd0.0001_ep5", "B_mlp64_do0.5_wd0.01_ep5", "C_mlp256_do0.2_wd0.0001_ep5"]
    out = []
    for cid in want:
        r = next((r for r in derived if r["config_id"] == cid), None)
        if r is None:
            continue
        lg = _job((r["config"], r["task_id"], ()))[3]
        snap = np.load(OOF_DIR / r["oof_file"])
        out.append({"config_id": cid, "task_id": r["task_id"], "max_abs_diff": float(np.abs(lg - snap).max()),
                    "bitwise_equal": bool(np.array_equal(lg.astype(np.float32), snap)),
                    "threads": torch.get_num_threads()})
        log(out[-1])
    (HERE / "logs" / "verify_snapshot.json").write_text(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------- selection
def fold_eval(y, s, task, thr):
    from common import auroc, balanced_accuracy

    out = {}
    for t in sorted(np.unique(task)):
        m = task == t
        out[int(t)] = {"bacc": balanced_accuracy(y[m], s[m] >= thr), "auroc": auroc(y[m], s[m]),
                       "n": int(m.sum()), "n_pos": int(y[m].sum())}
    return out


def loto_baselines(df):
    """Zero-shot SigLIP and normalized elapsed time under LOTO on the same pool rows as the heads."""
    from common import best_threshold
    from evaluate import fit_binned

    pool = df[df.pool & df.usable]
    y, task = pool.label.to_numpy(), pool.task_id.to_numpy()
    res = {}
    for name in ("zeroshot_pair", "zeroshot_sigmoid"):
        s = pool[f"score_{name}"].to_numpy(float)
        per = {}
        for t in sorted(np.unique(task)):   # threshold calibrated on the OTHER tasks, applied to the left-out one
            thr_t, _ = best_threshold(y[task != t], s[task != t])
            per[int(t)] = {**fold_eval(y[task == t], s[task == t], task[task == t], thr_t)[int(t)],
                           "threshold_from_other_tasks": thr_t}
        thr, pooled = best_threshold(y, s)
        at_pooled = fold_eval(y, s, task, thr)
        res[name] = {"score": "train.zero_shot (v1 definition)",
                     "per_fold_loto_threshold": per,
                     "mean_fold_bacc_loto_threshold": float(np.mean([v["bacc"] for v in per.values()])),
                     "pooled_threshold": thr, "pooled_bacc": pooled, "per_fold_pooled_threshold": at_pooled,
                     "mean_fold_bacc_pooled_threshold": float(np.mean([v["bacc"] for v in at_pooled.values()])),
                     "mean_fold_auroc": float(np.mean([v["auroc"] for v in at_pooled.values()]))}
    # normalized elapsed time: binned P(label=1 | t_norm) fit on pool TARGET rows of the other tasks (as v1's
    # evaluate.baselines fits on train target rows), applied to all left-out rows; pooled-OOF threshold.
    oof = np.full(len(pool), np.nan)
    tn = pool.t_norm.to_numpy(); tgt = (pool.role == "target").to_numpy()
    for t in sorted(np.unique(task)):
        fitm = (task != t) & tgt
        lookup, _ = fit_binned(tn[fitm], y[fitm])
        oof[task == t] = lookup(tn[task == t])
    thr, pooled = best_threshold(y, oof)
    per = fold_eval(y, oof, task, thr)
    res["elapsed_time_norm"] = {"score": "evaluate.fit_binned on t_seconds / episode max (20 quantile bins)",
                                "fit_rows": "pool & usable & role==target of the other tasks",
                                "pooled_threshold": thr, "pooled_bacc": pooled, "per_fold_pooled_threshold": per,
                                "mean_fold_bacc_pooled_threshold": float(np.mean([v["bacc"] for v in per.values()])),
                                "mean_fold_auroc": float(np.mean([v["auroc"] for v in per.values()]))}
    return res


def complexity(c):
    return (HEAD_RANK[c["head"]], c["epochs"])


def cmd_select(a):
    from common import best_threshold, write_json

    sources = parse_sources(a.sources)
    df, _, zs, meta = load_data(sources, need_inputs=False)
    for k, v in zs.items():
        df[f"score_{k}"] = v
    idx = pd.read_parquet(POOL_FILE)
    pos = {r: i for i, r in enumerate(idx.row)}
    recs = {}
    for line in OOF_JSONL.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            recs.setdefault(r["config_id"], {})[r["task_id"]] = r
    task_folds = folds(df)
    expected = [c for c in all_configs() if meta["input_B_valid"] or c["input"] != "B"]
    missing = [(c["id"], t) for c in expected for t in task_folds if t not in recs.get(c["id"], {})]
    if missing:
        raise SystemExit(f"{len(missing)} (config, fold) results missing, e.g. {missing[:5]}: run first")
    y_all = idx.label.to_numpy(); task_all = idx.task_id.to_numpy()
    rows = []
    for c in expected:
        s = np.full(len(idx), np.nan)
        for t in task_folds:
            sel = np.flatnonzero(task_all == t)
            arr = np.load(OOF_DIR / recs[c["id"]][t]["oof_file"])
            assert len(arr) == len(sel)
            s[sel] = arr
        assert np.isfinite(s).all()
        thr, pooled = best_threshold(y_all, s)
        per = fold_eval(y_all, s, task_all, thr)
        rows.append({"config_id": c["id"], "config": c, "threshold_logit": thr,
                     "threshold_prob": float(1 / (1 + np.exp(-thr))), "pooled_oof_bacc": pooled,
                     "mean_fold_bacc": float(np.mean([v["bacc"] for v in per.values()])),
                     "mean_fold_auroc": float(np.mean([v["auroc"] for v in per.values()])),
                     "folds": per})
    rows.sort(key=lambda r: (-r["mean_fold_bacc"], -r["mean_fold_auroc"], complexity(r["config"]), r["config_id"]))
    best = rows[0]["mean_fold_bacc"]
    tied = [r for r in rows if r["mean_fold_bacc"] >= best - TIE_EPS]
    best_auc = max(r["mean_fold_auroc"] for r in tied)
    tied_auc = [r for r in tied if r["mean_fold_auroc"] >= best_auc - TIE_EPS]
    chosen = sorted(tied_auc, key=lambda r: (complexity(r["config"]), -r["mean_fold_bacc"], -r["mean_fold_auroc"],
                                            r["config_id"]))[0]
    strict_auc = max(tied, key=lambda r: (r["mean_fold_auroc"], -HEAD_RANK[r["config"]["head"]]))
    for i, r in enumerate(rows, 1):
        r["rank_primary"] = i
    out = {"protocol": str(HERE / "PROTOCOL.md"), "meta": meta, "folds_task_ids": task_folds,
           "pool_rows": int(len(idx)), "pool_pos": int(y_all.sum()),
           "selection_rule": {
               "primary": "mean over LOTO folds of balanced accuracy at ONE global threshold; threshold = argmax "
                          "balanced accuracy on the config's pooled OOF logits (common.best_threshold)",
               "tie_break_as_implemented": f"configs with primary >= best-{TIE_EPS} are tied; among them keep those "
                                           f"with mean fold AUROC >= best-{TIE_EPS} (same tolerance); among those "
                                           "pick the simplest (linear < mlp64 < mlp256, then fewer epochs); "
                                           "remaining ties: higher primary, higher AUROC, config id",
               "alternative_reading": "if the tie-break used exact AUROC (no tolerance) the choice would be "
                                      f"{strict_auc['config_id']}"},
           "n_tied_primary": len(tied), "tied_primary_ids": [r["config_id"] for r in tied],
           "n_tied_after_auroc": len(tied_auc), "tied_after_auroc_ids": [r["config_id"] for r in tied_auc],
           "selected": {"config_id": chosen["config_id"], "config": chosen["config"],
                        "threshold_logit": chosen["threshold_logit"], "threshold_prob": chosen["threshold_prob"],
                        "mean_fold_bacc": chosen["mean_fold_bacc"], "mean_fold_auroc": chosen["mean_fold_auroc"],
                        "folds": chosen["folds"]},
           "baselines_loto": loto_baselines(df), "ranking": rows}
    if SELECTION.exists():
        old = json.loads(SELECTION.read_text())
        if old["selected"]["config_id"] != out["selected"]["config_id"]:
            raise SystemExit(f"selection.json exists with a different choice ({old['selected']['config_id']}); "
                             "refusing to overwrite")
        log("selection.json exists with the same selected config; rewriting identical selection")
    write_json(SELECTION, out)
    log(f"selected {chosen['config_id']}: mean fold bacc {chosen['mean_fold_bacc']:.4f}, AUROC "
        f"{chosen['mean_fold_auroc']:.4f}, thr(logit) {chosen['threshold_logit']:.4f}; tied on primary "
        f"{len(tied)}, after AUROC {len(tied_auc)}; exact-AUROC reading -> {strict_auc['config_id']}")
    for r in rows[:15]:
        log(f"  {r['config_id']:32s} bacc {r['mean_fold_bacc']:.4f} auroc {r['mean_fold_auroc']:.4f} folds "
            + " ".join(f"{v['bacc']:.3f}" for v in r["folds"].values()))
    for k, v in out["baselines_loto"].items():
        log(f"  baseline {k}: mean fold bacc (pooled thr) {v['mean_fold_bacc_pooled_threshold']:.4f} "
            f"AUROC {v['mean_fold_auroc']:.4f}"
            + (f"; LOTO thr {v['mean_fold_bacc_loto_threshold']:.4f}" if "mean_fold_bacc_loto_threshold" in v else ""))


# -------------------------------------------------------------------------------------------------- final
def cmd_final(a):
    import torch

    from common import best_threshold, runtime_info, set_determinism, sha256_file, write_json
    from evaluate import (BOOTSTRAP_SLICES, SAME_MODEL_ARGS, bootstrap, fit_binned, fmt, metrics_for,
                          slice_masks)

    if (FINAL / "metrics.json").exists():
        raise SystemExit("final_eval/metrics.json exists: the final evaluation runs once")
    sel = json.loads(SELECTION.read_text())
    cfg = sel["selected"]["config"]
    thr_v2 = sel["selected"]["threshold_logit"]
    FINAL.mkdir(exist_ok=True)
    torch.set_num_threads(a.threads)
    det = set_determinism(FIXED["seed"], "strict")
    sources = parse_sources(a.sources)
    df, X, zs, meta = load_data(sources)
    for k, v in zs.items():
        df[f"score_{k}"] = v
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    fitm = (df.pool & df.usable).to_numpy()
    tr = torch.from_numpy(np.flatnonzero(fitm))
    t0 = time.time()
    logits, model, info = fit_predict(cfg, X[cfg["input"]], y, tr, torch.arange(len(df)))
    torch.save({"config": cfg, "fixed": FIXED, "state_dict": model.state_dict(), "threshold_logit": thr_v2,
                "train_rows": "pool & usable (split in train/val, non-held-out tasks)", **info,
                "sources": meta["sources"]}, FINAL / "v2_selected.pt")
    df["score_v2_selected"] = logits
    log(f"refit {cfg['id']} on {len(tr)} pool rows in {time.time() - t0:.1f}s")
    # baselines: thresholds from the pool only (zero-shot: argmax bal. acc on the whole pool = LOTO refit
    # analogue; elapsed: refit on pool target rows, threshold = pooled-OOF threshold from selection.json)
    thresholds = {"v2_selected": thr_v2}
    pool = df[fitm]
    for name in ("zeroshot_pair", "zeroshot_sigmoid"):
        thr, _ = best_threshold(pool.label.to_numpy(), pool[f"score_{name}"].to_numpy(float))
        assert abs(thr - sel["baselines_loto"][name]["pooled_threshold"]) < 1e-9
        df[f"score_{name}_loto"] = df[f"score_{name}"]
        thresholds[f"{name}_loto"] = thr
    tg = pool[pool.role == "target"]
    lookup, binfo = fit_binned(tg.t_norm.to_numpy(), tg.label.to_numpy())
    df["score_elapsed_time_norm_loto"] = lookup(df.t_norm.to_numpy())
    thresholds["elapsed_time_norm_loto"] = sel["baselines_loto"]["elapsed_time_norm"]["pooled_threshold"]
    # v1 heads, read-only from the v1 run (its own thresholds), for side-by-side numbers on identical slices
    v1p = pd.read_parquet(V1_RUN / "train" / "predictions.parquet")
    v1t = json.loads((V1_RUN / "train" / "thresholds.json").read_text())
    multi = len(sources) > 1
    if not multi:
        v1p = v1p.set_index("sample_id").loc[df.sample_id]
        for m in ("mlp", "linear"):
            df[f"score_v1_{m}"] = v1p[f"score_{m}"].to_numpy()
            thresholds[f"v1_{m}"] = v1t[m]
    methods = ["v2_selected"] + (["v1_mlp", "v1_linear"] if not multi else []) + \
              ["zeroshot_pair_loto", "zeroshot_sigmoid_loto", "elapsed_time_norm_loto"]
    keep = ["sample_id", "source", "split", "task_id", "label", "role"] + [f"score_{m}" for m in methods]
    df[keep].to_parquet(FINAL / "predictions.parquet", index=False)
    res = {"note": "v2 was designed AFTER v1's held-out results were seen (PROTOCOL.md). v1 stays primary.",
           "selected": sel["selected"], "selection_sha256": sha256_file(SELECTION), "thresholds": thresholds,
           "threshold_sources": {"v2_selected": "pooled LOTO OOF (logit space)",
                                 "zeroshot_*_loto": "argmax bal. acc on the whole selection pool",
                                 "elapsed_time_norm_loto": "pooled LOTO OOF; scores refit on pool target rows",
                                 "v1_*": "v1 run thresholds (0.5 on sigmoid)"},
           "elapsed_bins": binfo, "refit": {k: v for k, v in info.items()}, "determinism": det,
           "runtime": runtime_info(), "sources": meta["sources"], "bootstrap_B": a.bootstrap,
           "same_model_args": list(SAME_MODEL_ARGS), "train_exclude_flags": EXCLUDE_FLAGS, "splits": {}}
    for split in ("test_episode", "test_heldout_task"):
        g = df[(df.split == split) & (df.label >= 0)].reset_index(drop=True)
        units = (g.source.astype(str) + ":" + g.task_id.astype(str) + ":" + g.episode_id.astype(str)).to_numpy()
        sr = {"n_episodes": int(len(np.unique(units))), "tasks": sorted(g.task_name.unique()), "slices": {}}
        for sname, mask in slice_masks(g, SAME_MODEL_ARGS, EXCLUDE_FLAGS).items():
            if not mask.any():
                continue
            gs = g[mask]
            yy = gs.label.to_numpy()
            sl = {"n": int(len(gs)), "n_pos": int(yy.sum()), "n_neg": int(len(yy) - yy.sum()),
                  "n_episodes": int(len(np.unique(units[mask]))), "methods": {}}
            for m in methods:
                s = gs[f"score_{m}"].to_numpy(dtype=float)
                r = metrics_for(yy, s, thresholds[m])
                if sname in BOOTSTRAP_SLICES:
                    r["bootstrap"] = bootstrap(units[mask], yy, s, thresholds[m], a.bootstrap, 0)
                r["per_task"] = {k: metrics_for(t.label.to_numpy(), t[f"score_{m}"].to_numpy(float), thresholds[m])
                                 for k, t in gs.groupby("task_name")}
                sl["methods"][m] = r
            sr["slices"][sname] = sl
        res["splits"][split] = sr
        log(f"evaluated {split}")
    write_json(FINAL / "metrics.json", res)
    lines = ["# v2 LOTO final evaluation\n",
             "**Caveat: v2 was designed after v1's held-out results were known. v1 remains the primary "
             "pre-registered result.**\n",
             f"Selected: `{sel['selected']['config_id']}` (mean LOTO fold bal. acc "
             f"{sel['selected']['mean_fold_bacc']:.3f}, AUROC {sel['selected']['mean_fold_auroc']:.3f}); "
             f"threshold logit {thr_v2:.4f} (p={sel['selected']['threshold_prob']:.4f}) from pooled OOF.\n",
             "Slices and metric code: model/evaluate.py (slice_masks, metrics_for, bootstrap; B="
             f"{a.bootstrap}, episode-level, seed 0). v1_* rows recomputed from v1 predictions with v1 thresholds.\n"]
    for split, sr in res["splits"].items():
        lines.append(f"\n## {split}\n\nepisodes={sr['n_episodes']}, tasks={', '.join(sr['tasks'])}\n")
        for sname, sl in sr["slices"].items():
            lines.append(f"\n### {split} / {sname}: n={sl['n']} (pos {sl['n_pos']} / neg {sl['n_neg']}), "
                         f"episodes={sl['n_episodes']}\n")
            lines.append("| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |")
            lines.append("|---|---:|---|---:|---|---:|---:|---|")
            for m in methods:
                r = sl["methods"][m]
                b = r.get("bootstrap", {})
                ci = lambda k: ("[" + ", ".join(fmt(x) for x in b[k]) + "]") if k in b else "–"  # noqa: E731
                c = r["confusion"]
                lines.append(f"| {m} | {fmt(r['balanced_accuracy'])} | {ci('balanced_accuracy_ci95')} | "
                             f"{fmt(r.get('auroc'))} | {ci('auroc_ci95')} | {fmt(r['precision'])} | "
                             f"{fmt(r['recall'])} | {c['tn']}/{c['fp']}/{c['fn']}/{c['tp']} |")
    (FINAL / "metrics.md").write_text("\n".join(lines) + "\n")
    log("wrote final_eval/metrics.json, metrics.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "select", "final", "verify-snapshot"])
    ap.add_argument("--sources", nargs="+", default=DEFAULT_SOURCES, help="features.pt::samples.parquet ...")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=3, help="torch threads per worker (final: total)")
    ap.add_argument("--limit", type=int, default=0, help="run at most N jobs (timing test)")
    ap.add_argument("--bootstrap", type=int, default=1000)
    a = ap.parse_args()
    {"run": cmd_run, "select": cmd_select, "final": cmd_final, "verify-snapshot": cmd_verify_snapshot}[a.cmd](a)
