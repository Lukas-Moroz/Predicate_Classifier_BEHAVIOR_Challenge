"""Paired encoder-size ablation report (DESIGN.md): base (open_v2_loto) vs so400m (this folder), same 24 LOTO folds, same
configs. Strict thresholds (per fold, chosen on the other folds) and pooled-OOF thresholds, per-fold AUROC, paired deltas.
Logic copied from strict_threshold/open_v2/strict_open_v2.py (best_threshold / balanced_accuracy / auroc / elapsed)."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
E = HERE.parent
sys.path.insert(0, str(E.parent))  # model/
from common import best_threshold, balanced_accuracy, auroc  # noqa: E402
from evaluate import fit_binned  # noqa: E402

import os
BASE = E / "open_v2_loto"
SO = Path(os.environ.get("REPORT_SO_DIR", HERE))   # override = plumbing test only (e.g. SO=BASE)


def recs(d):
    out = {}
    for l in (d / "oof_results.jsonl").read_text().splitlines():
        if l.strip():
            r = json.loads(l); out.setdefault(r["config_id"], {})[int(r["task_id"])] = r
    return out


def scores(d, idx, rec):
    s = np.full(len(idx), np.nan); task = idx.task_id.to_numpy()
    for t in np.unique(task):
        sel = np.flatnonzero(task == t); a = np.load(d / "oof_preds" / rec[int(t)]["oof_file"]); assert len(a) == len(sel); s[sel] = a
    assert np.isfinite(s).all()
    return s


def per_fold_bacc(y, s, task, strict):
    thr = None if strict else best_threshold(y, s)[0]
    return {int(t): balanced_accuracy(y[task == t], s[task == t] >= (best_threshold(y[task != t], s[task != t])[0] if strict else thr))
            for t in sorted(np.unique(task))}


def main():
    ib, isx = pd.read_parquet(BASE / "pred_index.parquet"), pd.read_parquet(SO / "pred_index.parquet")
    for i in (ib, isx):
        assert not i.split.eq("test_heldout_task").any()
    assert list(ib.sample_id) == list(isx.sample_id), "pred_index rows differ between base and so400m"
    assert ib.usable.equals(isx.usable)
    rb, rs = recs(BASE), recs(SO)
    u = ib.usable.to_numpy(); g = ib[u].reset_index(drop=True)
    y, task = g.label.to_numpy().astype(int), g.task_id.to_numpy()
    tn, tgt = g.t_norm.to_numpy(), (g.role == "target").to_numpy()
    el = np.full(len(g), np.nan)
    for t in sorted(np.unique(task)):
        fm = (task != t) & tgt; lk, _ = fit_binned(tn[fm], y[fm]); el[task == t] = lk(tn[task == t])
    sel_b = json.loads((BASE / "selection.json").read_text())["selected"]["config_id"]
    sel_s = json.loads((SO / "selection.json").read_text())["selected"]["config_id"] if (SO / "selection.json").exists() else None
    folds = sorted(np.unique(task)); need = math.ceil(0.8 * len(folds))
    el_s, el_p = per_fold_bacc(y, el, task, True), per_fold_bacc(y, el, task, False)
    out, rows = {"folds": [int(t) for t in folds], "selected_base": sel_b, "selected_so400m": sel_s, "configs": {}}, []
    for cid in sorted(set(rb) & set(rs)):
        if len(rb[cid]) != len(folds) or len(rs[cid]) != len(folds):
            continue
        sb, ss = scores(BASE, ib, rb[cid])[u], scores(SO, isx, rs[cid])[u]
        r = {}
        for enc, s in (("base", sb), ("so400m", ss)):
            st, po = per_fold_bacc(y, s, task, True), per_fold_bacc(y, s, task, False)
            au = {int(t): auroc(y[task == t], s[task == t]) for t in folds}
            gap = float(np.mean(list(st.values())) - np.mean(list(el_s.values())))
            ahead = sum(st[t] > el_s[t] for t in folds)
            r[enc] = {"strict_bacc": float(np.mean(list(st.values()))), "pooled_bacc": float(np.mean(list(po.values()))),
                      "auroc": float(np.mean(list(au.values()))), "gap_strict": gap, "ahead_strict": int(ahead), "need": need,
                      "verified_strict": bool(gap >= 0.05 and ahead >= need), "per_fold_strict": st, "per_fold_auroc": au}
        d_b = [r["so400m"]["per_fold_strict"][t] - r["base"]["per_fold_strict"][t] for t in folds]
        d_a = [r["so400m"]["per_fold_auroc"][t] - r["base"]["per_fold_auroc"][t] for t in folds]
        r["paired"] = {"delta_strict_bacc": float(np.mean(d_b)), "so400m_better_folds_bacc": int(sum(x > 0 for x in d_b)),
                       "delta_auroc": float(np.mean(d_a)), "so400m_better_folds_auroc": int(sum(x > 0 for x in d_a))}
        out["configs"][cid] = r
        rows.append((cid, r))
    (Path(os.environ.get("REPORT_OUT", HERE)) / "report.json").write_text(json.dumps(out, indent=1))
    L = ["# open_v2 encoder-size ablation: base vs so400m (same folds, same configs)", "",
         f"Folds {len(folds)}; rule: strict gap >= 0.05 and ahead in >= {need}. Elapsed (strict) {np.mean(list(el_s.values())):.3f}.",
         f"Selected: base `{sel_b}`, so400m `{sel_s}`.", "",
         "| config | base strict bacc / AUROC | so400m strict bacc / AUROC | delta bacc (folds so400m better) | delta AUROC (folds) | verified base / so400m |",
         "|---|---|---|---|---|---|"]
    for cid, r in rows:
        b, s, p = r["base"], r["so400m"], r["paired"]
        mark = (" **(sel base)**" if cid == sel_b else "") + (" **(sel so400m)**" if cid == sel_s else "")
        L.append(f"| {cid}{mark} | {b['strict_bacc']:.3f} / {b['auroc']:.3f} | {s['strict_bacc']:.3f} / {s['auroc']:.3f} | "
                 f"{p['delta_strict_bacc']:+.3f} ({p['so400m_better_folds_bacc']}/{len(folds)}) | {p['delta_auroc']:+.3f} "
                 f"({p['so400m_better_folds_auroc']}/{len(folds)}) | {b['verified_strict']} / {s['verified_strict']} |")
    (Path(os.environ.get("REPORT_OUT", HERE)) / "REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
