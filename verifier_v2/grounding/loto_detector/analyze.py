"""Oracle vs detector crops under the same LOTO folds / config / rows. Writes results.json, results_tables.md."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]; V3 = V2 / "model/experiments/v3_joint"
sys.path.insert(0, str(V3))
import numpy as np, pandas as pd                       # noqa: E402
import loto_v3 as L                                    # noqa: E402
import fit_loto_cfg as C                               # noqa: E402
from common import auroc, balanced_accuracy            # noqa: E402

CFG = C.CFG
sources = L.parse_sources(C.DET)
df, _, zs, meta = L.load_data(sources, need_inputs=False)
for k, v in zs.items():
    df[f"score_{k}"] = v
idx = L.build_pred_index(df)
old = pd.read_parquet(V3 / "pred_index.parquet")
same = [c for c in idx.columns if c != "flags"]
assert idx.reset_index(drop=True)[same].equals(old.reset_index(drop=True)[same])
folds = L.folds(df)


def assemble(dirpath):
    s = np.full(len(idx), np.nan); t_all = idx.task_id.to_numpy()
    for t in folds:
        sel = np.flatnonzero(t_all == t); a = np.load(Path(dirpath) / f"{CFG}__task{t}.npy"); assert len(a) == len(sel); s[sel] = a
    assert np.isfinite(s).all(); return s


s_det, s_orc = assemble(HERE / "oof_det"), assemble(V3 / "oof_preds")
u = idx.usable.to_numpy(); iu = idx[u].reset_index(drop=True)
pp_o = L.per_predicate_scores(iu, s_orc[u]); pp_d = L.per_predicate_scores(iu, s_det[u])
# check: oracle numbers equal v3_joint selection.json
sel = json.loads((V3 / "selection.json").read_text())
for p in pp_o:
    assert abs(pp_o[p]["mean_fold_bacc"] - sel["selected"]["per_predicate"][p]["mean_fold_bacc"]) < 1e-9
# detector logits at the ORACLE threshold (sensitivity)
pp_dt = {}
for p in pp_o:
    m = (iu.predicate == p).to_numpy()
    pp_dt[p] = L.fold_eval(iu.label.to_numpy()[m], s_det[u][m], iu.task_id.to_numpy()[m], pp_o[p]["threshold_logit"])
# baselines recomputed on detector data
pool = df[df.pool & df.usable]
base = L.loto_baselines(pool)
for p in base:
    for k in ("elapsed_time_norm", "phase_lookup", "majority"):
        assert abs(base[p][k]["mean_fold_bacc"] - sel["baselines_loto"][p][k]["mean_fold_bacc"]) < 1e-9, (p, k)
vv_d = L.visually_verified(pp_d, {p: b["elapsed_time_norm"] for p, b in base.items()})
vv_o = L.visually_verified(pp_o, {p: b["elapsed_time_norm"] for p, b in base.items()})

res = {"config": CFG, "folds": folds, "per_predicate": {}}
for p in pp_o:
    fo, fd = pp_o[p]["folds"], pp_d[p]["folds"]
    res["per_predicate"][p] = {
        "n_folds": pp_o[p]["n_folds"],
        "oracle": {k: pp_o[p][k] for k in ("mean_fold_bacc", "mean_fold_auroc", "threshold_logit")},
        "detector": {k: pp_d[p][k] for k in ("mean_fold_bacc", "mean_fold_auroc", "threshold_logit")},
        "delta_bacc": pp_d[p]["mean_fold_bacc"] - pp_o[p]["mean_fold_bacc"],
        "delta_auroc": pp_d[p]["mean_fold_auroc"] - pp_o[p]["mean_fold_auroc"],
        "detector_at_oracle_threshold_bacc": float(np.mean([v["bacc"] for v in pp_dt[p].values()])),
        "per_fold": {t: {"oracle_bacc": fo[t]["bacc"], "det_bacc": fd[t]["bacc"], "oracle_auroc": fo[t]["auroc"],
                         "det_auroc": fd[t]["auroc"], "n": fo[t]["n"], "n_pos": fo[t]["n_pos"]} for t in sorted(fo)},
        "folds_detector_worse_bacc": int(sum(fd[t]["bacc"] < fo[t]["bacc"] for t in fo)),
        "elapsed_bacc": base[p]["elapsed_time_norm"]["mean_fold_bacc"],
        "zeroshot_sigmoid_detector": base[p]["zeroshot_sigmoid"].get("mean_fold_bacc"),
        "zeroshot_sigmoid_oracle": sel["baselines_loto"][p]["zeroshot_sigmoid"].get("mean_fold_bacc"),
        "visually_verified_oracle": vv_o[p]["visually_verified"], "visually_verified_detector": vv_d[p]["visually_verified"],
        "gap_vs_elapsed_oracle": vv_o[p]["gap"], "gap_vs_elapsed_detector": vv_d[p]["gap"],
        "folds_ahead_oracle": vv_o[p]["folds_ahead"], "folds_ahead_detector": vv_d[p]["folds_ahead"]}

# ------------------------------------------------------------------------------------------------ slices
ex = pd.concat([pd.read_parquet(V2 / f"grounding/detector_sets/owlv2_cfd3195b/{d}/detector_extra.parquet") for d in
                ("open_hard", "inside_v2", "toggled_v1")], ignore_index=True)
dd = df.merge(ex, on="sample_id", how="left", validate="one_to_one")   # same row order as df (left merge)
assert (dd.sample_id.to_numpy() == df.sample_id.to_numpy()).all()
dd.index = df.index
sl = dd.loc[idx.row.to_numpy()].reset_index(drop=True)
assert (sl.sample_id.to_numpy() == idx.sample_id.to_numpy()).all()
nodet = sl.det_flags.fillna("").str.contains("no_detection").to_numpy()


def ctr_out(x0, y0, x1, y1, o0, p0, o1, p1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ~((cx >= o0) & (cx <= o1) & (cy >= p0) & (cy <= p1))   # NaN -> True; masked by nodet below


def iou(a, b):
    ix = np.clip(np.minimum(a[2], b[2]) - np.maximum(a[0], b[0]), 0, None); iy = np.clip(np.minimum(a[3], b[3]) - np.maximum(a[1], b[1]), 0, None)
    inter = ix * iy; ua = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - inter
    return inter / np.maximum(ua, 1e-9)


g = lambda c: sl[c].to_numpy(float)   # noqa: E731
orc = [g("oracle_x0"), g("oracle_y0"), g("oracle_x1"), g("oracle_y1")]
item_out = ctr_out(g("obj_x0"), g("obj_y0"), g("obj_x1"), g("obj_y1"), *[orc[0], orc[1], orc[2], orc[3]])
cont_out = ctr_out(g("cont_x0"), g("cont_y0"), g("cont_x1"), g("cont_y1"), *orc) if "cont_x0" in sl else np.zeros(len(sl), bool)
is_in = (sl.predicate == "inside").to_numpy() if (sl.predicate == "inside").any() else (sl.predicate.str.startswith("inside")).to_numpy()
confused = np.where(is_in, item_out | cont_out, item_out) & ~nodet
dcrop = [g("crop_x0"), g("crop_y0"), g("crop_x1"), g("crop_y1")]
conf_iou = (iou(dcrop, orc) < 0.3) & ~nodet
print("predicates", sorted(sl.predicate.unique()))


def slice_metrics(mask, p, thr_o, thr_d):
    m = mask & u & (idx.predicate == p).to_numpy()
    if m.sum() == 0:
        return {"n": 0}
    y = idx.label.to_numpy()[m]; so, sd = s_orc[m], s_det[m]
    po, pd_ = so >= thr_o, sd >= thr_d
    out = {"n": int(m.sum()), "n_pos": int(y.sum()), "acc_oracle": float((po == y).mean()), "acc_detector": float((pd_ == y).mean()),
           "pred_changed_share": float((po != pd_).mean()), "n_tasks": int(idx.task_id.to_numpy()[m].size and len(set(idx.task_id.to_numpy()[m])))}
    if 0 < y.sum() < len(y):
        out.update(bacc_oracle=balanced_accuracy(y, po), bacc_detector=balanced_accuracy(y, pd_),
                   auroc_oracle=auroc(y, so), auroc_detector=auroc(y, sd))
    return out


sl_res = {}
role = idx.role.to_numpy()
for p in pp_o:
    to, td = pp_o[p]["threshold_logit"], pp_d[p]["threshold_logit"]
    pm = (idx.predicate == p).to_numpy()
    sl_res[p] = {"all_usable": slice_metrics(np.ones(len(idx), bool), p, to, td),
                 "no_detection": slice_metrics(nodet, p, to, td), "detected": slice_metrics(~nodet, p, to, td),
                 "confused_centre": slice_metrics(confused, p, to, td), "not_confused": slice_metrics(~confused & ~nodet, p, to, td),
                 "confused_iou_lt_0.3": slice_metrics(conf_iou, p, to, td),
                 "n_rows_total_incl_unusable": {"no_detection": int((nodet & pm).sum()), "confused_centre": int((confused & pm).sum()),
                                                "all": int(pm.sum())}}
    for r in sorted(set(role[pm])):
        sl_res[p][f"role_{r}__confused_centre"] = slice_metrics(confused & (role == r), p, to, td)
        sl_res[p][f"role_{r}__all"] = slice_metrics(role == r, p, to, td)
res["slices"] = sl_res
res["meta"] = {"detector_sources": [s["features"] for s in meta["sources"]], "usable_rows": int(u.sum())}
(HERE / "results.json").write_text(json.dumps(res, indent=1, default=float))

# --------------------------------------------------------------------------------------------- markdown
f3 = lambda x: "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.3f}"   # noqa: E731
Lm = ["| predicate (folds) | oracle bacc / AUROC | detector bacc / AUROC | Δ bacc | Δ AUROC | detector at oracle thr. | folds worse | elapsed | gap vs elapsed (oracle → detector) | verified oracle → detector |", "|---|---|---|---|---|---|---|---|---|---|"]
for p, r in res["per_predicate"].items():
    Lm.append(f"| {p} ({r['n_folds']}) | {f3(r['oracle']['mean_fold_bacc'])} / {f3(r['oracle']['mean_fold_auroc'])} | {f3(r['detector']['mean_fold_bacc'])} / {f3(r['detector']['mean_fold_auroc'])} | {r['delta_bacc']:+.3f} | {r['delta_auroc']:+.3f} | {f3(r['detector_at_oracle_threshold_bacc'])} | {r['folds_detector_worse_bacc']}/{r['n_folds']} | {f3(r['elapsed_bacc'])} | {r['gap_vs_elapsed_oracle']:+.3f} → {r['gap_vs_elapsed_detector']:+.3f} | {'yes' if r['visually_verified_oracle'] else 'no'} → {'yes' if r['visually_verified_detector'] else 'no'} |")
Lm += ["", "Per fold (bacc oracle → detector):"]
for p, r in res["per_predicate"].items():
    Lm.append(f"- {p}: " + ", ".join(f"{t}: {v['oracle_bacc']:.3f}→{v['det_bacc']:.3f}" for t, v in r["per_fold"].items()))
Lm += ["", "Slices (usable rows; accuracy oracle → detector; each at its own pooled threshold):", "", "| predicate | slice | n (pos) | acc oracle → detector | bacc oracle → detector | AUROC oracle → detector | predictions changed |", "|---|---|---|---|---|---|---|"]
for p, d in sl_res.items():
    for k, v in d.items():
        if k == "n_rows_total_incl_unusable" or v.get("n", 0) == 0:
            continue
        b = f"{f3(v['bacc_oracle'])} → {f3(v['bacc_detector'])}" if "bacc_oracle" in v else "-"
        a = f"{f3(v['auroc_oracle'])} → {f3(v['auroc_detector'])}" if "auroc_oracle" in v else "-"
        Lm.append(f"| {p} | {k} | {v['n']} ({v['n_pos']}) | {f3(v['acc_oracle'])} → {f3(v['acc_detector'])} | {b} | {a} | {v['pred_changed_share']:.1%} |")
(HERE / "results_tables.md").write_text("\n".join(Lm) + "\n")
print("\n".join(Lm))
