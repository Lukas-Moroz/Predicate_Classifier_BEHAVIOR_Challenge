"""LOTO trainer on spatial SigLIP features (PROTOCOL_V3 exp. 2). Rules and candidate list: DESIGN.md. Run via pyrun.sh.

  run     fit configs x LOTO folds for one encoder tag; resumable (one JSON line per (config, fold)).
  select  per-predicate pooled-OOF thresholds, macro-mean selection (v3_joint rule), LOTO baselines,
          "visually verified" -> runs/<tag>/selection.json + selection.md.
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import splib as S  # noqa: E402
from splib import L3, log  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = S.HERE


def out_dir(a):
    if a.out:
        return Path(a.out)
    if a.smoke:
        return HERE / "runs_smoke" / f"{a.tag}{a.suffix}"
    return HERE / "runs" / a.tag


def check_args(a):
    if a.suffix and not a.smoke:
        raise SystemExit("--suffix (subset feature dirs) requires --smoke: subset runs are plumbing only")
    if a.smoke and not a.suffix:
        raise SystemExit("--smoke is meant for the *_sub40 dirs: pass --suffix _sub40")


def selected_configs(a):
    cfgs = S.spatial_configs()
    if a.only:
        cfgs = [c for c in cfgs if re.search(a.only, c["id"])]
    return cfgs


_W = {}


def _worker_init(tag, root, suffix, threads):
    import torch

    from common import set_determinism

    torch.set_num_threads(threads)
    set_determinism(S.FIXED["seed"], "strict")
    _W.update(L=S.load_all(tag, root, suffix, local="pool"))


def _job(args):
    import torch

    cfg, task, snap, tolerant = args
    L = _W["L"]
    dl = L["dl"]
    sel = (dl.pool & dl.usable).to_numpy()
    tr = np.flatnonzero(sel & (dl.task_id != task).to_numpy())
    te = np.flatnonzero((dl.task_id == task).to_numpy())    # local rows are the pool rows: all get OOF logits
    t0 = time.time()
    try:
        logits, _, info = S.fit_any(cfg, L["inp"], L["y"], torch.from_numpy(tr), torch.from_numpy(te), snapshot_epochs=snap)
    except Exception as e:  # noqa: BLE001
        if not tolerant:
            raise
        return cfg, task, te, None, {"error": repr(e)}, time.time() - t0, torch.get_num_threads()
    return cfg, task, te, logits, info, time.time() - t0, torch.get_num_threads()


def cmd_run(a):
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from common import auroc, runtime_info

    check_args(a)
    o = L3.Out(out_dir(a))
    o.root.mkdir(parents=True, exist_ok=True); o.oof_dir.mkdir(exist_ok=True); o.logs.mkdir(exist_ok=True)
    L = S.load_all(a.tag, a.root, a.suffix, local="pool", need_inputs=False)
    df, meta = L["df"], L["meta"]
    idx = L3.build_pred_index(df)
    if o.pred_index.exists():
        old = pd.read_parquet(o.pred_index)
        if not old.reset_index(drop=True).equals(idx.reset_index(drop=True)):
            raise ValueError("pred_index.parquet differs from current data: refusing to resume")
    else:
        idx.to_parquet(o.pred_index, index=False)
    v3p = S.V3DIR / "pred_index.parquet"
    if not a.smoke and v3p.exists():
        cols = ["sample_id", "task_id", "label", "predicate", "usable"]
        if not pd.read_parquet(v3p)[cols].reset_index(drop=True).equals(idx[cols].reset_index(drop=True)):
            raise ValueError("pool / OOF rows differ from v3_joint/pred_index.parquet")
        log("pred_index matches v3_joint/pred_index.parquet (sample_id, task_id, label, predicate, usable)")
    pool = df[df.pool & df.usable]
    task_folds = L3.folds(df)
    log(f"tag={a.tag} suffix={a.suffix!r} dirs={L['dirs']}")
    log(f"predicates={meta['predicates']} heldout_tasks={meta['heldout_tasks']} folds={task_folds} "
        f"pool usable rows={len(pool)} by predicate {pool.groupby('predicate').size().to_dict()} OOF rows={len(idx)}")
    assert not set(meta["heldout_tasks"]) & set(task_folds)
    assert set(pool.split) <= {"train", "val"}
    cfgs = selected_configs(a)
    done = set()
    if o.oof_jsonl.exists():
        for line in o.oof_jsonl.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if (o.oof_dir / r["oof_file"]).exists():
                    done.add((r["config_id"], r["task_id"]))
    by_id = {c["id"]: c for c in cfgs}
    jobs = []
    for c in cfgs:
        for t in task_folds:
            if c["epochs"] == 20 and (c["id"], t) not in done:
                has5 = c["input"] in ("G", "GC")
                jobs.append((c, t, (5,) if has5 and (c["id"].replace("_ep20", "_ep5"), t) not in done else (), a.smoke))
            elif c["epochs"] == 5 and (c["id"], t) not in done and (c["id"].replace("_ep5", "_ep20"), t) in done:
                jobs.append((c, t, (), a.smoke))

    def cost(j):
        c = j[0]
        cells = {None: 0, "grid2x2": 4, "grid4x4": 16}[S.INPUTS[c["input"]]["grid"]]
        return -(c["epochs"] * (1 + (c["hidden"] or 0) / 16) * (1 + 6 * cells))

    jobs.sort(key=cost)
    n_remaining = sum(1 for c in cfgs for t in task_folds if (c["id"], t) not in done)
    log(f"configs={len(cfgs)} (config x fold) total={len(cfgs) * len(task_folds)} done={len(done)} remaining={n_remaining} "
        f"(as {len(jobs)} fits) workers={a.workers} threads/worker={a.threads}")
    if a.limit:
        jobs = jobs[:a.limit]
    (o.logs / f"runtime_{time.strftime('%Y%m%dT%H%M%S')}.json").write_text(json.dumps(
        {"runtime": runtime_info(), "meta": meta, "args": vars(a), "feature_dirs": L["dirs"],
         "loto_v3_sha256": S.L3_SHA256, "splib_sha256": __import__("hashlib").sha256((HERE / "splib.py").read_bytes()).hexdigest(),
         "loto_spatial_sha256": __import__("hashlib").sha256(Path(__file__).read_bytes()).hexdigest()}, indent=1, default=str))
    if not jobs:
        return
    ctx = mp.get_context("spawn")
    t0 = time.time()
    lab = df[df.pool].label.to_numpy(); usable = df[df.pool].usable.to_numpy()
    with ProcessPoolExecutor(a.workers, mp_context=ctx, initializer=_worker_init,
                             initargs=(a.tag, a.root, a.suffix, a.threads)) as ex, \
            open(o.oof_jsonl, "a") as fh, open(o.logs / "failed.jsonl", "a") as ff:
        futs = [ex.submit(_job, j) for j in jobs]
        for n, fut in enumerate(as_completed(futs), 1):
            cfg, task, te, logits, info, secs, nthr = fut.result()
            if logits is None:
                ff.write(json.dumps({"config_id": cfg["id"], "task_id": task, **info}) + "\n"); ff.flush()
                log(f"[{n}/{len(jobs)}] {cfg['id']} task{task}: FAILED (tolerated, smoke) {info['error']}")
                continue
            snaps = info.pop("snapshots")
            outs = [(cfg, logits, info, None)]
            for ep, (lg, losses) in snaps.items():
                c5 = by_id[cfg["id"].replace("_ep20", f"_ep{ep}")]
                outs.append((c5, lg, {**info, "epoch_train_loss": losses},
                             f"epoch-{ep} snapshot of the {cfg['id']} fit (same seed/data order; constant lr)"))
            u = usable[te]; y = lab[te][u]
            for c, lg, inf, derived in outs:
                name = f"{c['id']}__task{task}.npy"
                np.save(o.oof_dir / name, lg.astype(np.float32))
                rec = {"config_id": c["id"], "config": c, "task_id": task, "oof_file": name,
                       "n_pred_rows": int(len(te)), "n": int(u.sum()), "n_pos": int(y.sum()),
                       "auroc_usable_all_predicates": auroc(y, lg[u]), "seconds": round(secs, 2), "threads": nthr,
                       **inf, "derived_from": derived, "fixed": S.FIXED, "finished": time.strftime("%FT%T")}
                fh.write(json.dumps(rec) + "\n"); fh.flush(); os.fsync(fh.fileno())
                log(f"[{n}/{len(jobs)}] {c['id']} task{task}: auroc(all preds)={rec['auroc_usable_all_predicates']:.3f} "
                    f"{secs:.1f}s (elapsed {time.time() - t0:.0f}s)")


def _recs(o):
    recs = {}
    for line in o.oof_jsonl.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            recs.setdefault(r["config_id"], {})[r["task_id"]] = r
    return recs


def cmd_select(a):
    from common import best_threshold, write_json

    check_args(a)
    o = L3.Out(out_dir(a))
    if a.smoke:   # tolerate single-class folds: NaN-aware means (plumbing only)
        L3._mean = lambda per, k: S.macro([v[k] for v in per.values()], smoke=True)
    L = S.load_all(a.tag, a.root, a.suffix, local="pool", need_inputs=False)
    df, meta, zs = L["df"], L["meta"], L["zs"]
    for k, v in zs.items():
        df[f"score_{k}"] = v
    idx = pd.read_parquet(o.pred_index)
    assert idx.reset_index(drop=True).equals(L3.build_pred_index(df).reset_index(drop=True))
    recs = _recs(o)
    task_folds = L3.folds(df)
    expected = S.spatial_configs()
    if a.only:
        expected = selected_configs(a)
    complete = [c for c in expected if all(t in recs.get(c["id"], {}) for t in task_folds)]
    missing = [c["id"] for c in expected if c not in complete]
    partial = bool(missing)
    if missing and not (a.allow_partial or a.smoke):
        raise SystemExit(f"{len(missing)} configs incomplete (e.g. {missing[:5]}): run first, or --allow-partial")
    if not complete:
        raise SystemExit("no complete config")
    oof = L3.load_oof(o, idx, [c["id"] for c in complete], recs, task_folds)
    u = idx.usable.to_numpy()
    idx_u = idx[u].reset_index(drop=True)
    rows = []
    for c in complete:
        s_u = oof[c["id"]][u]
        pp = L3.per_predicate_scores(idx_u, s_u)
        thr_g, _ = best_threshold(idx_u.label.to_numpy(), s_u)
        pp_g = L3.per_predicate_scores(idx_u, s_u, shared_thr=thr_g)
        rows.append({"config_id": c["id"], "config": c, "source": a.tag,
                     "macro_bacc": S.macro([v["mean_fold_bacc"] for v in pp.values()], a.smoke),
                     "macro_auroc": S.macro([v["mean_fold_auroc"] for v in pp.values()], a.smoke),
                     "per_predicate": pp, "shared_threshold_logit": thr_g,
                     "macro_bacc_shared_threshold": S.macro([v["mean_fold_bacc"] for v in pp_g.values()], a.smoke),
                     "per_predicate_shared_threshold": {p: v["mean_fold_bacc"] for p, v in pp_g.items()}})
    if a.smoke:
        for r in rows:
            for k in ("macro_bacc", "macro_auroc", "macro_bacc_shared_threshold"):
                if not np.isfinite(r[k]):
                    r[k] = -1.0
    rows, tied, tied_auc, chosen, strict_auc = S.choose(rows, "macro_bacc", "macro_auroc")
    _, _, _, chosen_g, _ = S.choose([dict(r) for r in rows], "macro_bacc_shared_threshold", "macro_auroc")
    for i, r in enumerate(rows, 1):
        r["rank_primary"] = i
    pool = df[df.pool & df.usable]
    try:
        base = L3.loto_baselines(pool)
        pe = pool.assign(score_zeroshot_pair=pool["score_zeroshot_pair_ext"])
        for p, b in L3.loto_baselines(pe).items():
            base[p]["zeroshot_pair_ext"] = b["zeroshot_pair"]
    except Exception as e:  # noqa: BLE001
        if not a.smoke:
            raise
        log(f"SMOKE: baselines failed on degenerate data ({e!r}); continuing without them")
        base = None
    fam_best = {}
    for fam in S.INPUTS:
        fr = [r for r in rows if r["config"]["input"] == fam]
        if fr:
            fam_best[fam] = S.choose(list(fr), "macro_bacc", "macro_auroc")[3]["config_id"]
    by = {r["config_id"]: r for r in rows}
    vv = vvf = None
    if base is not None:
        elapsed = {p: b["elapsed_time_norm"] for p, b in base.items()}
        vv = L3.visually_verified(chosen["per_predicate"], elapsed)
        vvf = {fam: L3.visually_verified(by[cid]["per_predicate"], elapsed) for fam, cid in fam_best.items()}
    out = {"protocol": [str(S.EXPS / "PROTOCOL_V3.md"), str(S.EXPS / "v2_loto" / "PROTOCOL.md")], "design": str(HERE / "DESIGN.md"),
           "tag": a.tag, "suffix": a.suffix, "feature_dirs": L["dirs"], "smoke": a.smoke, "partial": partial,
           "missing_configs": missing, "meta": meta, "folds_task_ids": task_folds, "pool_rows": int(u.sum()),
           "pool_pos": int(idx_u.label.sum()), "pool_rows_by_predicate": idx_u.groupby("predicate").size().to_dict(),
           "folds_by_predicate": {p: sorted(int(t) for t in g.task_id.unique()) for p, g in idx_u.groupby("predicate")},
           "loto_v3_sha256": S.L3_SHA256,
           "selection_rule": {"primary": "macro mean over predicates of mean-fold balanced accuracy at one pooled-OOF threshold per predicate",
                              "tie_break": f"within {S.TIE_EPS}: macro AUROC (within {S.TIE_EPS}), then (input_rank, head_rank, epochs) simplicity (DESIGN.md)",
                              "alternative_reading_exact_auroc": strict_auc["config_id"],
                              "sensitivity_single_shared_threshold": chosen_g["config_id"]},
           "n_tied_primary": len(tied), "tied_primary_ids": [r["config_id"] for r in tied],
           "n_tied_after_auroc": len(tied_auc), "tied_after_auroc_ids": [r["config_id"] for r in tied_auc],
           "selected": {"config_id": chosen["config_id"], "config": chosen["config"], "macro_bacc": chosen["macro_bacc"],
                        "macro_auroc": chosen["macro_auroc"],
                        "thresholds_logit": {p: v["threshold_logit"] for p, v in chosen["per_predicate"].items()},
                        "per_predicate": chosen["per_predicate"]},
           "family_best": fam_best, "baselines_loto": base, "visually_verified": vv, "visually_verified_family_best": vvf,
           "ranking": rows}
    if o.selection.exists() and not a.smoke:
        old = json.loads(o.selection.read_text())
        if old["selected"]["config_id"] != out["selected"]["config_id"]:
            raise SystemExit(f"selection.json exists with a different choice ({old['selected']['config_id']}); refusing to overwrite")
        log("selection.json exists with the same selected config; rewriting identical selection")
    write_json(o.selection, out)
    write_md(o, out)
    log(f"selected {chosen['config_id']}: macro bacc {chosen['macro_bacc']:.4f}, macro AUROC {chosen['macro_auroc']:.4f}; "
        f"tied {len(tied)}, after AUROC {len(tied_auc)}; partial={partial} smoke={a.smoke}")
    print((o.root / "selection.md").read_text())


def write_md(o, s):
    head = " (SMOKE: plumbing only, NOT a result)" if s["smoke"] else (" (PARTIAL: not usable for M2)" if s["partial"] else "")
    sel = s["selected"]
    L = [f"# spatial LOTO selection {s['tag']}{head}\n",
         f"Pool rows {s['pool_rows']} by predicate {s['pool_rows_by_predicate']}; folds {s['folds_task_ids']}.",
         f"Selected `{sel['config_id']}`: macro LOTO bal. acc {sel['macro_bacc']:.3f}, macro AUROC {sel['macro_auroc']:.3f}; "
         f"tied primary {s['n_tied_primary']}, after AUROC {s['n_tied_after_auroc']}; exact-AUROC reading "
         f"`{s['selection_rule']['alternative_reading_exact_auroc']}`; shared-threshold reading "
         f"`{s['selection_rule']['sensitivity_single_shared_threshold']}`.\n",
         "## Best config per input family\n", "| family | config | macro bacc | macro AUROC | " + " | ".join(sel["per_predicate"]) + " |",
         "|---|---|---|---|" + "---|" * len(sel["per_predicate"])]
    by = {r["config_id"]: r for r in s["ranking"]}
    for fam, cid in s["family_best"].items():
        r = by[cid]
        L.append(f"| {fam} | {cid} | {r['macro_bacc']:.3f} | {r['macro_auroc']:.3f} | "
                 + " | ".join(f"{r['per_predicate'][p]['mean_fold_bacc']:.3f}" for p in sel["per_predicate"]) + " |")
    L.append("\n## Top 12 configs\n\n| rank | config | macro bacc | macro AUROC | " + " | ".join(sel["per_predicate"]) + " |")
    L.append("|---|---|---|---|" + "---|" * len(sel["per_predicate"]))
    for r in s["ranking"][:12]:
        L.append(f"| {r['rank_primary']} | {r['config_id']} | {r['macro_bacc']:.3f} | {r['macro_auroc']:.3f} | "
                 + " | ".join(f"{r['per_predicate'][p]['mean_fold_bacc']:.3f}" for p in sel["per_predicate"]) + " |")
    (o.root / "selection.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "select"])
    ap.add_argument("--tag", required=True, choices=list(S.TAGS))
    ap.add_argument("--root", default=str(S.FEATURE_ROOT))
    ap.add_argument("--suffix", default="", help="feature dir suffix, e.g. _sub40 (smoke only)")
    ap.add_argument("--out", default="")
    ap.add_argument("--smoke", action="store_true", help="plumbing only: tolerate degenerate folds; writes to runs_smoke/")
    ap.add_argument("--only", default="", help="regex on config id (run/select a subset)")
    ap.add_argument("--allow-partial", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    {"run": cmd_run, "select": cmd_select}[a.cmd](a)
