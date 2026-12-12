"""INSIDE tracker: visibility as a question (D) vs the confidence-threshold tracker (B), PROTOCOL.md section
'Visibility vs the confidence-threshold tracker'. Same frames, truth and scoring as ../v3_joint/tracker/tracker.md; the latch is
loto_v3.latch, unchanged (its `visible` argument is the observation mask).

  B         every frame is an observation (no visibility information); confident = |logit - thr| >= delta
  D         observation iff the Q1 logit >= tau_v (pooled-OOF threshold + shift in SHIFTS), same latch
  B_oracle  observation iff the TRUE flag says visible (v3_joint rule; upper bound, not deployable)
(k, delta[, shift]) chosen nested LOTO (other folds choose, left-out fold scores) and globally. Logits: OOF logits of the selected
config of arm A1 (Q0 and Q1 of the SAME model); B is also run on arm A0's Q0 logits.
Run: bash run.sh tracker
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import loto_q as Q  # noqa: E402
import loto_v3 as L  # noqa: E402

SHIFTS = (-1.0, 0.0, 1.0, 2.0)
PRE_MARGIN, PRE_FOLDS = 0.02, 4     # pre-registered reading (PROTOCOL.md)


def main():
    from common import auroc, balanced_accuracy, best_threshold, binary_metrics, write_json
    from evaluate import fit_binned

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE))
    a = ap.parse_args()
    out = Path(a.out)
    D = Q.load_q(need_img=False)
    R, Qr = D["R"], D["Qr"]
    tasks = Q.fold_tasks(Qr)
    recs = Q.read_recs(out)
    sel = {arm: json.loads((out / f"selection_{arm}.json").read_text()) for arm in ("A0", "A1")}
    logit = {}
    thr_q0, thr_vis = {}, None
    for arm in ("A0", "A1"):
        cid = sel[arm]["selected"]
        rk = next(x for x in sel[arm]["ranking"] if x["config_id"] == cid)
        s = Q.load_arm_oof(out, Qr, arm, cid, tasks, recs)
        logit[arm] = s
        thr_q0[arm] = rk["per_predicate"]["inside"]["threshold_logit"]
        if arm == "A1":
            thr_vis = rk["per_question"]["Q1|inside"]["threshold_logit"]
    ins = R[R.src == "inside"].copy()                     # every INSIDE pool frame (incl. not_visible)
    ix0 = Qr[Qr.group == "Q0|inside"].set_index("row").index
    for arm in ("A0", "A1"):
        sq = pd.Series(logit[arm], index=Qr.index)
        ins[f"z_{arm}"] = sq[Qr.group == "Q0|inside"].set_axis(Qr.row[Qr.group == "Q0|inside"].to_numpy()).reindex(ins.row).to_numpy() - thr_q0[arm]
    sv = pd.Series(logit["A1"], index=Qr.index)[Qr.group == "Q1|inside"].set_axis(Qr.row[Qr.group == "Q1|inside"].to_numpy())
    ins["vis_logit"] = sv.reindex(ins.row).to_numpy()
    assert np.isfinite(ins[["z_A0", "z_A1", "vis_logit"]].to_numpy()).all()
    ins["visible_true"] = ~L.flag_mask(ins["flags"], ["not_visible"])
    ins["truth"] = ins.label_geometry.astype(int)
    assert (ins.truth == ins.label).all()
    g = ins.sort_values(["src", "task_id", "episode_id", "args", "frame"]).reset_index(drop=True)
    assert not g.duplicated(["src", "task_id", "episode_id", "args", "frame"]).any()
    seqs = [np.asarray(ix) for ix in g.groupby(["src", "task_id", "episode_id", "args"], sort=False).indices.values()]
    y = g.truth.to_numpy(); task = g.task_id.to_numpy(); vis_true = g.visible_true.to_numpy()
    folds = sorted(int(t) for t in np.unique(task))
    assert folds == sorted(int(t) for t in Qr.loc[Qr.group == "Q0|inside", "task_id"].unique() if t in set(folds))
    log = lambda *x: print(time.strftime("[%F %T]"), *x, flush=True)  # noqa: E731

    def per_fold(pred, mask=None):
        m0 = np.ones(len(y), bool) if mask is None else mask
        return {t: balanced_accuracy(y[(task == t) & m0], pred[(task == t) & m0]) for t in folds}

    def run_latch(z, obs, k, d):
        st = np.zeros(len(g), np.int8)
        for ix in seqs:
            st[ix] = L.latch(z[ix], obs[ix], k, d)
        return st

    def grid_search(z, obs_fn, shifts):
        grid = {}
        for sh in shifts:
            obs = obs_fn(sh)
            for k in L.TRACK_K:
                for d in L.TRACK_DELTA:
                    st = run_latch(z, obs, k, d)
                    pf = per_fold(st)
                    grid[(k, d, sh)] = {"per_fold": pf, "mean": float(np.mean(list(pf.values()))), "state": st}
        key = lambda c: (grid[c]["mean"], -c[0], -c[1], -abs(c[2]))  # noqa: E731
        glob = max(grid, key=key)
        nested, npred = {}, np.zeros(len(g), np.int8)
        for t in folds:
            others = [u for u in folds if u != t]
            c = max(grid, key=lambda c: (np.mean([grid[c]["per_fold"][u] for u in others]), -c[0], -c[1], -abs(c[2])))
            nested[t] = {"k": c[0], "delta": c[1], "shift": c[2], "bacc": grid[c]["per_fold"][t]}
            npred[task == t] = grid[c]["state"][task == t]
        return grid, glob, nested, npred

    allobs = np.ones(len(g), bool)
    z1, z0 = g.z_A1.to_numpy(), g.z_A0.to_numpy()
    vl = g.vis_logit.to_numpy()
    methods, extra = {}, {}

    def record(name, grid, glob, nested, npred, note):
        pf = per_fold(npred)
        methods[name] = {"mean_fold_bacc": float(np.mean(list(pf.values()))), "per_fold": pf, "note": note,
                         "global_choice": {"k": glob[0], "delta": glob[1], "shift": glob[2]},
                         "global_mean_fold_bacc": grid[glob]["mean"], "global_per_fold": grid[glob]["per_fold"],
                         "nested_choices": nested, "state_global": grid[glob]["state"], "state_nested": npred}

    for name, z, note in (("B_A1logits", z1, "confidence-threshold latch, no visibility info, A1 model's Q0 logits"),
                          ("B_A0logits", z0, "same, A0 (original-only) model's Q0 logits")):
        log(name)
        gr, gl, ne, npd = grid_search(z, lambda sh: allobs, (0.0,))
        record(name, gr, gl, ne, npd, note)
    log("B_oracle")
    gr, gl, ne, npd = grid_search(z1, lambda sh: vis_true, (0.0,))
    record("B_oracle_visibility_A1logits", gr, gl, ne, npd, "skips frames the simulator flags not_visible (not deployable)")
    log("D")
    gr, gl, ne, npd = grid_search(z1, lambda sh: (vl - thr_vis) >= sh, SHIFTS)
    record("D_visibility_question_A1", gr, gl, ne, npd,
           f"observation iff Q1 logit - {thr_vis:.3f} >= shift (shift in {SHIFTS}); Q0 and Q1 from the same A1 model")
    # per-frame references
    pf_pred = (z1 >= 0).astype(np.int8)
    pred_vis = (vl - thr_vis) >= 0
    per_frame = {"per_frame_all_frames": (per_fold(pf_pred), 1.0),
                 "per_frame_abstain_predicted_invisible": (per_fold(pf_pred, pred_vis), float(pred_vis.mean())),
                 "per_frame_abstain_true_not_visible": (per_fold(pf_pred, vis_true), float(vis_true.mean()))}
    tn = g.t_seconds.to_numpy() / g.groupby(["src", "task_id", "episode_id"]).t_seconds.transform("max").replace(0, np.nan).to_numpy()
    tn = np.nan_to_num(tn, nan=0.0); tgt = (g.role == "target").to_numpy()
    el = np.full(len(g), np.nan)
    for t in folds:
        lookup, _ = fit_binned(tn[(task != t) & tgt], y[(task != t) & tgt])
        el[task == t] = lookup(tn[task == t])
    el_thr, _ = best_threshold(y, el)
    per_frame["elapsed_time_norm"] = (per_fold((el >= el_thr).astype(np.int8)), 1.0)
    # Q1 quality for the not_visible detection (visible label)
    q1 = {}
    for t in folds:
        m = task == t
        q1[t] = {"bacc": balanced_accuracy(vis_true[m], (vl[m] - thr_vis) >= 0), "auroc": auroc(vis_true[m].astype(int), vl[m]),
                 "n": int(m.sum()), "not_visible_rate": float((~vis_true[m]).mean())}
    # verdict (pre-registered)
    d_n, b_n = methods["D_visibility_question_A1"], methods["B_A1logits"]
    wins = sum(d_n["per_fold"][t] > b_n["per_fold"][t] for t in folds)
    diff = d_n["mean_fold_bacc"] - b_n["mean_fold_bacc"]
    verdict = {"D_minus_B_nested": diff, "folds_D_ahead": int(wins), "n_folds": len(folds), "need_margin": PRE_MARGIN, "need_folds": PRE_FOLDS,
               "D_better_than_B": bool(diff >= PRE_MARGIN and wins >= PRE_FOLDS),
               "D_minus_B_A0logits_nested": d_n["mean_fold_bacc"] - methods["B_A0logits"]["mean_fold_bacc"],
               "folds_D_ahead_of_B_A0logits": int(sum(d_n["per_fold"][t] > methods["B_A0logits"]["per_fold"][t] for t in folds))}
    res = {"folds": folds, "n_frames": int(len(g)), "n_not_visible": int((~vis_true).sum()), "n_sequences": len(seqs),
           "selected": {arm: sel[arm]["selected"] for arm in sel}, "threshold_q0_logit": thr_q0, "threshold_vis_logit": thr_vis,
           "grid_k": L.TRACK_K, "grid_delta": L.TRACK_DELTA, "grid_shift": SHIFTS, "verdict": verdict, "q1_quality_inside": q1,
           "methods": {k: {kk: vv for kk, vv in v.items() if not kk.startswith("state")} for k, v in methods.items()},
           "per_frame": {k: {"per_fold": v[0], "mean_fold_bacc": float(np.mean(list(v[0].values()))), "coverage": v[1]} for k, v in per_frame.items()},
           "reference_v3_joint_tracker": "tracker_nested_loto 0.673, tracker_global 0.680, elapsed 0.674 (v3_joint/tracker/tracker.md; other training data)",
           "scoring": "per-frame balanced accuracy vs label_geometry on ALL INSIDE pool frames incl. not_visible; mean over LOTO folds"}
    (out / "tracker").mkdir(exist_ok=True)
    write_json(out / "tracker" / "tracker_results.json", res)
    fp = g[["sample_id", "task_id", "episode_id", "args", "frame", "truth", "visible_true", "vis_logit"]].copy()
    fp["z_A1"], fp["z_A0"] = z1, z0
    for k, v in methods.items():
        fp[f"{k}_nested"] = v["state_nested"]; fp[f"{k}_global"] = v["state_global"]
    fp.to_parquet(out / "tracker" / "frame_predictions.parquet", index=False)
    ordr = ["B_A0logits", "B_A1logits", "D_visibility_question_A1", "B_oracle_visibility_A1logits"]
    L_ = [f"# INSIDE tracker: visibility question (D) vs confidence-threshold tracker (B)\n",
          f"Frames {len(g)} ({int((~vis_true).sum())} not_visible), {len(seqs)} sequences, folds {folds}. Truth = label_geometry on all frames. "
          f"A0 `{sel['A0']['selected']}`, A1 `{sel['A1']['selected']}`. tau_v logit {thr_vis:.3f}.\n",
          "| method | nested-LOTO mean fold bacc | per fold | global choice (k, delta, shift) | global mean |", "|---|---|---|---|---|"]
    for n in ordr:
        m = methods[n]
        L_.append(f"| {n} | {m['mean_fold_bacc']:.3f} | " + ", ".join(f"{t}: {v:.3f}" for t, v in m["per_fold"].items())
                  + f" | {m['global_choice']['k']}, {m['global_choice']['delta']}, {m['global_choice']['shift']} | {m['global_mean_fold_bacc']:.3f} |")
    for n, v in res["per_frame"].items():
        L_.append(f"| {n} | {v['mean_fold_bacc']:.3f} | " + ", ".join(f"{t}: {x:.3f}" for t, x in v["per_fold"].items()) + f" | coverage {v['coverage']:.3f} | |")
    L_.append("\nQ1 (is visible) on INSIDE frames, predicted from the crop, per fold: "
              + ", ".join(f"{t}: bacc {v['bacc']:.3f} / AUROC {v['auroc']:.3f}" for t, v in q1.items()))
    L_.append(f"\nVerdict (pre-registered: D beats B if nested mean fold bacc is higher by >= {PRE_MARGIN} and D wins >= {PRE_FOLDS} of {len(folds)} folds): "
              f"D - B = {diff:+.3f}, D ahead in {wins}/{len(folds)} folds -> {'D BETTER' if verdict['D_better_than_B'] else 'no evidence that the visibility question helps'}. "
              f"vs B on A0 logits: {verdict['D_minus_B_A0logits_nested']:+.3f} ({verdict['folds_D_ahead_of_B_A0logits']}/{len(folds)}).")
    (out / "tracker" / "tracker.md").write_text("\n".join(L_) + "\n")
    print("\n".join(L_))


if __name__ == "__main__":
    main()
