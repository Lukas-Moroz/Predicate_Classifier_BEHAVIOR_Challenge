"""Milestone M2 (PROTOCOL_V3 addendum 2026-12-01: M1 merged into M2). DO NOT RUN `final` before all LOTO runs are complete.

  select  choose the SINGLE model by the LOTO rule over the union {v3_joint's A configs} + {all 50 configs of each encoder};
          uses saved selection.json files only (no held-out data). -> final_m2/m2_selection.json  (refuses to change it)
  final   ONE evaluation of that model on test_episode and test_heldout_task (v1 slices, bootstrap, baselines), refit on the
          whole pool with the pooled-OOF thresholds. Guarded: needs --i-confirm-m2; writes final_m2/STARTED before any
          held-out data is read; refuses if STARTED or metrics.json exists. Never rerun.
  --smoke plumbing path: uses runs_smoke/<tag>_sub40 selections, writes final_m2_smoke/, fits on the `train` split only,
          treats `val` as 'test_episode' and masks every real test_* label to -1 before anything is computed.
"""
import argparse
import hashlib
import json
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


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dirs_for(a):
    runs = HERE / ("runs_smoke" if a.smoke else "runs")
    out = Path(a.out) if a.out else HERE / ("final_m2_smoke" if a.smoke else "final_m2")
    return runs, ("_sub40" if a.smoke else ""), out


def cmd_select(a):
    runs, suf, outd = dirs_for(a)
    v3p = S.V3DIR / "selection.json"
    v3 = json.loads(v3p.read_text())
    rows, srcs = [], {"v3_joint": str(v3p)}
    for r in v3["ranking"]:
        rows.append({**r, "source": "v3_joint"})
    ref = (v3["folds_task_ids"], v3["pool_rows"])
    for t in a.tags:
        p = runs / f"{t}{suf}" / "selection.json"
        s = json.loads(p.read_text())
        if not a.smoke:
            if s.get("partial") or s.get("smoke"):
                raise SystemExit(f"{p}: partial or smoke selection cannot be used for M2")
            if (s["folds_task_ids"], s["pool_rows"]) != ref:
                raise SystemExit(f"{p}: folds/pool differ from v3_joint's: candidates are not comparable")
        srcs[t] = str(p)
        rows += [{**r, "source": t} for r in s["ranking"]]
    ranked, tied, tied_auc, chosen, strict = S.choose(rows, "macro_bacc", "macro_auroc")
    for r in ranked:
        r["rank_primary"] = None
    out = {"protocol": str(S.EXPS / "PROTOCOL_V3.md"), "rule": "v3_joint rule on the union (DESIGN.md)", "smoke": a.smoke,
           "inputs": {k: {"path": v, "sha256": sha(v)} for k, v in srcs.items()},
           "chosen": {"source": chosen["source"], "config_id": chosen["config_id"], "config": chosen["config"],
                      "macro_bacc": chosen["macro_bacc"], "macro_auroc": chosen["macro_auroc"],
                      "thresholds_logit": {p: v["threshold_logit"] for p, v in chosen["per_predicate"].items()},
                      "per_predicate": {p: {k: v[k] for k in ("mean_fold_bacc", "mean_fold_auroc", "n_folds")}
                                        for p, v in chosen["per_predicate"].items()}},
           "n_tied_primary": len(tied), "tied_primary": [(r["source"], r["config_id"]) for r in tied],
           "n_tied_after_auroc": len(tied_auc), "tied_after_auroc": [(r["source"], r["config_id"]) for r in tied_auc],
           "exact_auroc_reading": [strict["source"], strict["config_id"]],
           "top20": [{"source": r["source"], "config_id": r["config_id"], "macro_bacc": r["macro_bacc"],
                      "macro_auroc": r["macro_auroc"]} for r in ranked[:20]]}
    if a.force and a.smoke:   # plumbing only: pick a named candidate "source:config_id"
        src, cid = a.force.split(":", 1)
        r = next(r for r in rows if r["source"] == src and r["config_id"] == cid)
        out["chosen"].update(source=src, config_id=cid, config=r["config"],
                             thresholds_logit={p: v["threshold_logit"] for p, v in r["per_predicate"].items()})
        out["forced_for_smoke"] = a.force
    outd.mkdir(exist_ok=True)
    f = outd / "m2_selection.json"
    if f.exists():
        old = json.loads(f.read_text())["chosen"]
        if (old["source"], old["config_id"]) != (out["chosen"]["source"], out["chosen"]["config_id"]):
            raise SystemExit(f"{f} exists with a different choice {old['source']}:{old['config_id']}; refusing to overwrite")
    f.write_text(json.dumps(out, indent=1))
    log(f"M2 selection: {out['chosen']['source']}:{out['chosen']['config_id']} macro bacc {out['chosen']['macro_bacc']:.4f} "
        f"AUROC {out['chosen']['macro_auroc']:.4f}; tied primary {len(tied)}, after AUROC {len(tied_auc)}; wrote {f}")
    for t in out["top20"][:8]:
        log("  ", t)


def cmd_final(a):
    import torch

    from common import best_threshold, runtime_info, set_determinism, sha256_file, write_json
    from evaluate import BOOTSTRAP_SLICES, SAME_MODEL_ARGS, bootstrap, fit_binned, fmt, metrics_for, slice_masks

    runs, suf, outd = dirs_for(a)
    if not a.smoke and not a.i_confirm_m2:
        raise SystemExit("final = milestone M2 (held-out evaluated ONCE). Pass --i-confirm-m2.")
    sel_f = outd / "m2_selection.json"
    if not sel_f.exists():
        raise SystemExit("run `select` first")
    if (outd / "metrics.json").exists() or (outd / "STARTED").exists():
        raise SystemExit("final_m2 already ran or started: the held-out evaluation runs once")
    m2 = json.loads(sel_f.read_text())
    if m2["smoke"] != a.smoke:
        raise SystemExit("m2_selection.json smoke flag differs from --smoke")
    for k, v in m2["inputs"].items():
        if sha(v["path"]) != v["sha256"]:
            raise SystemExit(f"{v['path']} changed since `select`")
    ch = m2["chosen"]; cfg = ch["config"]; thr_sel = ch["thresholds_logit"]
    (outd / "STARTED").write_text(time.strftime("%FT%T") + f" {ch['source']}:{ch['config_id']}\n")
    torch.set_num_threads(a.threads)
    det = set_determinism(S.FIXED["seed"], "strict")
    src_sel = json.loads(Path(m2["inputs"][ch["source"]]["path"]).read_text())
    if ch["source"] == "v3_joint":
        df, X, zs, meta = L3.load_data(L3.parse_sources(L3.DEFAULT_SOURCES))
        for k, v in zs.items():
            df[f"score_{k}"] = v
        inp, fit = X["A"], None
    else:
        Ld = S.load_all(ch["source"], S.FEATURE_ROOT, suf, local="all")
        df, meta, inp = Ld["df"], Ld["meta"], Ld["inp"]
        for k, v in Ld["zs"].items():
            df[f"score_{k}"] = v
    if a.smoke:   # never touch real test labels
        df.loc[df.split.str.startswith("test_"), "label"] = -1
        df["split"] = np.where(df.split == "val", "test_episode", df.split)
        df["label_masked_smoke"] = True
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    fitm = (df.pool & df.usable).to_numpy()
    if a.smoke:
        fitm &= (df.split == "train").to_numpy()
    tr = torch.from_numpy(np.flatnonzero(fitm))
    t0 = time.time()
    if ch["source"] == "v3_joint":
        logits, model, info = L3.fit_predict(cfg, inp, y, tr, torch.arange(len(df)))
    else:
        logits, model, info = S.fit_any(cfg, inp, y, tr, torch.arange(len(df)))
    torch.save({"config": cfg, "source": ch["source"], "fixed": S.FIXED, "state_dict": model.state_dict(),
                "thresholds_logit": thr_sel, **info}, outd / "m2_selected.pt")
    df["score_m2_selected"] = logits
    log(f"refit {ch['source']}:{cfg['id']} on {len(tr)} pool rows in {time.time() - t0:.1f}s")
    v2p = pd.read_parquet(S.EXPS / "v2_loto" / "final_eval" / "predictions.parquet")[["sample_id", "score_v2_selected"]]
    v2thr = json.loads((S.EXPS / "v2_loto" / "selection.json").read_text())["selected"]["threshold_logit"]
    df = df.merge(v2p, on="sample_id", how="left")
    res = {"milestone": "M2 (single LOTO-selected model over v3_joint + spatial candidates; M1 merged)", "chosen": ch,
           "m2_selection_sha256": sha256_file(sel_f), "smoke": a.smoke,
           "seen_before_M2": {"open": "test_heldout_task (task 11) seen twice before (v1, v2); test_episode seen (v1, v2)",
                              "inside": "test_heldout_task (task 85) and test_episode unseen until now",
                              "toggled_on": "test_heldout_task (task 89) and test_episode unseen until now"},
           "elapsed_bins": {}, "refit": info, "determinism": det, "runtime": runtime_info(), "sources": meta["sources"],
           "bootstrap_B": a.bootstrap, "same_model_args": list(SAME_MODEL_ARGS),
           "train_exclude_flags": L3.EXCLUDE_FLAGS + L3.IMAGE_EXCLUDE_FLAGS, "thresholds": {}, "predicates": {}}
    pred_cols = []
    for p in meta["predicates"]:
        pm = (df.predicate == p).to_numpy()
        pool = df[fitm & pm]
        th = {"m2_selected": thr_sel[p]}
        sc = {"m2_selected": df.score_m2_selected.to_numpy()}
        base = src_sel["baselines_loto"][p]
        for name in ("zeroshot_pair", "zeroshot_sigmoid", "zeroshot_pair_ext"):
            if name not in base or "undefined" in base[name] or f"score_{name}" not in df:
                continue
            thr, _ = best_threshold(pool.label.to_numpy(), pool[f"score_{name}"].to_numpy(float))
            if not a.smoke:
                assert abs(thr - base[name]["pooled_threshold"]) < 1e-9, name
            th[f"{name}_loto"] = thr; sc[f"{name}_loto"] = df[f"score_{name}"].to_numpy()
        tg = pool[pool.role == "target"]
        lookup, binfo = fit_binned(tg.t_norm.to_numpy(), tg.label.to_numpy())
        res["elapsed_bins"][p] = binfo
        sc["elapsed_time_norm_loto"] = lookup(df.t_norm.to_numpy())
        th["elapsed_time_norm_loto"] = base["elapsed_time_norm"]["pooled_threshold"]
        rates = pool.groupby("phase_name").label.mean()
        prior = float(pool.label.mean())
        sc["phase_lookup"] = df.phase_name.map(rates).fillna(prior).to_numpy()
        th["phase_lookup"] = base["phase_lookup"]["pooled_threshold"]
        sc["majority"] = np.full(len(df), prior); th["majority"] = 0.5 if prior >= 0.5 else 1.0 + 1e-9
        if p == "open":
            sc["v2_selected_open_only"] = df.score_v2_selected.to_numpy(); th["v2_selected_open_only"] = v2thr
        res["thresholds"][p] = th
        methods = list(sc)
        for m in methods:
            col = f"score_{p}_{m}"
            df[col] = np.where(pm, sc[m], np.nan); pred_cols.append(col)
        pr = {}
        for split in ("test_episode", "test_heldout_task"):
            g = df[pm & (df.split == split).to_numpy() & (df.label >= 0).to_numpy()].reset_index(drop=True)
            if not len(g):
                continue
            units = (g.source.astype(str) + ":" + g.task_id.astype(str) + ":" + g.episode_id.astype(str)).to_numpy()
            sr = {"n_episodes": int(len(np.unique(units))), "tasks": sorted(g.task_name.unique()), "slices": {}}
            masks = slice_masks(g, SAME_MODEL_ARGS, L3.EXCLUDE_FLAGS)
            masks["train_filter"] = masks["train_filter"] & ~L3.flag_mask(g["flags"], L3.IMAGE_EXCLUDE_FLAGS)
            for sname, mask in masks.items():
                if not mask.any():
                    continue
                gs = g[mask]
                yy = gs.label.to_numpy()
                sl = {"n": int(len(gs)), "n_pos": int(yy.sum()), "n_neg": int(len(yy) - yy.sum()),
                      "n_episodes": int(len(np.unique(units[mask]))), "methods": {}}
                for m in methods:
                    s = gs[f"score_{p}_{m}"].to_numpy(dtype=float)
                    r = metrics_for(yy, s, th[m])
                    if sname in BOOTSTRAP_SLICES:
                        r["bootstrap"] = bootstrap(units[mask], yy, s, th[m], a.bootstrap, 0)
                    r["per_task"] = {k: metrics_for(t.label.to_numpy(), t[f"score_{p}_{m}"].to_numpy(float), th[m])
                                     for k, t in gs.groupby("task_name")}
                    sl["methods"][m] = r
                sr["slices"][sname] = sl
            pr[split] = sr
            log(f"evaluated {p} {split}")
        res["predicates"][p] = pr
    keep = ["sample_id", "source", "predicate", "split", "task_id", "episode_id", "label", "role", "flags"] + pred_cols
    df[keep].to_parquet(outd / "predictions.parquet", index=False)
    write_json(outd / "metrics.json", res)
    L = [f"# M2 final evaluation{' (SMOKE: plumbing only, val used as test_episode)' if a.smoke else ''}\n",
         f"Chosen `{ch['source']}:{cfg['id']}` (macro LOTO bal. acc {ch['macro_bacc']:.3f}); per-predicate thresholds (logit) "
         f"{json.dumps({k: round(v, 4) for k, v in thr_sel.items()})} from pooled LOTO OOF.\n",
         "Seen before M2: " + "; ".join(f"{k}: {v}" for k, v in res["seen_before_M2"].items()) + "\n",
         f"Slices/metrics: model/evaluate.py (bootstrap B={a.bootstrap}, episode-level).\n"]
    for p, pr in res["predicates"].items():
        for split, sr in pr.items():
            L.append(f"\n## {p} / {split}\n\nepisodes={sr['n_episodes']}, tasks={', '.join(sr['tasks'])}\n")
            for sname, sl in sr["slices"].items():
                L.append(f"\n### {p} / {split} / {sname}: n={sl['n']} (pos {sl['n_pos']} / neg {sl['n_neg']}), episodes={sl['n_episodes']}\n")
                L.append("| method | bal. acc | 95% CI | AUROC | 95% CI | precision | recall | TN/FP/FN/TP |")
                L.append("|---|---:|---|---:|---|---:|---:|---|")
                for m, r in sl["methods"].items():
                    b = r.get("bootstrap", {})
                    ci = lambda k: ("[" + ", ".join(fmt(x) for x in b[k]) + "]") if k in b else "-"  # noqa: E731
                    c = r["confusion"]
                    L.append(f"| {m} | {fmt(r['balanced_accuracy'])} | {ci('balanced_accuracy_ci95')} | {fmt(r.get('auroc'))} | "
                             f"{ci('auroc_ci95')} | {fmt(r['precision'])} | {fmt(r['recall'])} | {c['tn']}/{c['fp']}/{c['fn']}/{c['tp']} |")
    (outd / "metrics.md").write_text("\n".join(L) + "\n")
    log(f"wrote {outd}/metrics.json, metrics.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["select", "final"])
    ap.add_argument("--tags", nargs="+", default=list(S.TAGS))
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--force", default="", help="smoke only: 'source:config_id' to exercise a path")
    ap.add_argument("--out", default="", help="output dir (default final_m2/ or final_m2_smoke/)")
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--i-confirm-m2", action="store_true")
    a = ap.parse_args()
    {"select": cmd_select, "final": cmd_final}[a.cmd](a)
