"""Phase-only baselines for OPEN(top_cabinet_tynnnw_1): how much of the label is predictable WITHOUT pixels.
Fit on train episodes only, scored on held-out episodes. Read-only; writes OUT_DIR/phase_baselines.json.

B0 majority (train)
B1 elapsed time t (s): open iff a <= t < b, (a, b) grid-searched on train (no episode length needed)
B2 normalized progress t/T: open iff a <= t/T < b (uses T = episode length: not available online, an upper bound)
B3 skill-annotation state machine (oracle annotations; same information a skill/stage tracker would provide):
   before the first 'open door' skill -> closed; after the last 'close door' skill ends -> closed;
   between them, outside door skills -> open; inside an 'open door' skill -> open iff a door was already opened
   earlier OR within-skill progress >= p_open; inside a 'close door' skill -> open iff this is not the last close
   OR within-skill progress < p_close. (p_open, p_close) grid-searched on train.
Metrics: accuracy, balanced accuracy, F1 for each class; on ALL frames and on the DOOR_SKILL slice
(open/close-door skill, cabinet center in frustum, unflagged) defined in manifest.json.

Usage: phase_baselines.py DATASET_DIR ANNOT_DIR SPLITS_V1 CODEX_SPLIT_MANIFEST OUT_DIR
"""
import json
import os
import sys

import numpy as np
import pandas as pd


def metrics(y, p):
    y, p = np.asarray(y, bool), np.asarray(p, bool)
    tp, tn = int((y & p).sum()), int((~y & ~p).sum())
    fp, fn = int((~y & p).sum()), int((y & ~p).sum())
    rec_o = tp / max(tp + fn, 1)
    rec_c = tn / max(tn + fp, 1)
    f1 = lambda a, b, c: 2 * a / max(2 * a + b + c, 1)  # noqa: E731
    return {"n": int(len(y)), "acc": round((tp + tn) / max(len(y), 1), 4), "bal_acc": round((rec_o + rec_c) / 2, 4),
            "f1_open": round(f1(tp, fp, fn), 4), "f1_closed": round(f1(tn, fn, fp), 4),
            "confusion_tn_fp_fn_tp": [tn, fp, fn, tp]}


def skill_features(ann, frames):
    segs = []
    for s in ann["skill_annotation"]:
        fd = s["frame_duration"]
        for a, b in (fd if isinstance(fd[0], list) else [fd]):
            segs.append((a, b, "|".join(s["skill_description"])))
    segs.sort()
    opens = [x for x in segs if "open door" in x[2]]
    closes = [x for x in segs if "close door" in x[2]]
    first_open, last_close_end = opens[0][0], closes[-1][1]
    kind = np.full(len(frames), "", dtype=object)
    prog = np.zeros(len(frames))
    n_prev_open = np.zeros(len(frames), int)
    is_last_close = np.zeros(len(frames), bool)
    for a, b, desc in segs:
        m = (frames >= a) & (frames < b)
        if "open door" in desc:
            kind[m] = "open"
            n_prev_open[m] = sum(1 for x in opens if x[0] < a)
        elif "close door" in desc:
            kind[m] = "close"
            is_last_close[m] = (a, b, desc) == closes[-1]
        prog[m] = (frames[m] - a) / max(b - a, 1)
    return dict(first_open=first_open, last_close_end=last_close_end, kind=kind, prog=prog,
                n_prev_open=n_prev_open, is_last_close=is_last_close)


def b3_predict(F, frames, p_open, p_close):
    pred = (frames >= F["first_open"]) & (frames < F["last_close_end"])
    o = F["kind"] == "open"
    pred[o] = (F["n_prev_open"][o] > 0) | (F["prog"][o] >= p_open)
    c = F["kind"] == "close"
    pred[c] = (~F["is_last_close"][c]) | (F["prog"][c] < p_close)
    return pred


def main(ds, ann_dir, splits_v1, codex_manifest, out):
    idx = pd.read_parquet(f"{ds}/index_qc.parquet")
    idx["t"] = idx.frame_index / 30.0
    idx["T"] = idx.groupby("episode_index").frame_index.transform("max") / 30.0
    idx["door_skill"] = idx.skill.str.contains("open door|close door") & ~idx.flag_not_in_view & ~idx.flag_any
    feats = {}
    for ep, d in idx.groupby("episode_index"):
        ann = json.load(open(f"{ann_dir}/episode_{int(d.raw_episode_id.iloc[0]):08d}.json"))
        feats[ep] = skill_features(ann, d.frame_index.values)
    v1 = json.load(open(splits_v1))
    cx = json.load(open(codex_manifest))["splits"]
    splits = {"v1": (v1["train"], v1["val"] + v1["test"], v1["test"]),
              "codex": ([e["episode_index"] for e in cx["train"]["episodes"]],
                        [e["episode_index"] for e in cx["validation"]["episodes"] + cx["test"]["episodes"]],
                        [e["episode_index"] for e in cx["test"]["episodes"]])}
    grid_t = np.arange(0, 600, 1.0)
    grid_u = np.linspace(0, 1, 201)
    grid_p = np.linspace(0, 1, 41)
    res = {}
    for name, (tr, _, te) in splits.items():
        trd, ted = idx[idx.episode_index.isin(tr)], idx[idx.episode_index.isin(te)]
        y = trd.open_target.values
        maj = y.mean() >= 0.5

        def fit_window(x, grid):
            best, arg = -1, None
            cum_o = [(y & (x < g)).sum() for g in grid]
            cum_c = [(~y & (x < g)).sum() for g in grid]
            no, nc = y.sum(), (~y).sum()
            for i in range(len(grid)):
                for j in range(i + 1, len(grid)):
                    tp = cum_o[j] - cum_o[i]
                    tn = nc - (cum_c[j] - cum_c[i])
                    ba = (tp / no + tn / nc) / 2
                    if ba > best:
                        best, arg = ba, (float(grid[i]), float(grid[j]))
            return arg

        a1 = fit_window(trd.t.values, grid_t)
        a2 = fit_window((trd.t / trd["T"]).values, grid_u)
        best, a3 = -1, None
        for po in grid_p:
            for pc in grid_p:
                pr = np.concatenate([b3_predict(feats[ep], d.frame_index.values, po, pc)
                                     for ep, d in trd.groupby("episode_index")])
                yy = np.concatenate([d.open_target.values for _, d in trd.groupby("episode_index")])
                m = metrics(yy, pr)["bal_acc"]
                if m > best:
                    best, a3 = m, (float(po), float(pc))
        out_s = {"train_episodes": tr, "test_episodes": te,
                 "fitted": {"B1_window_s": a1, "B2_window_progress": a2, "B3_p_open_p_close": a3}}
        for slice_name, mask in (("all", np.ones(len(ted), bool)), ("door_skill", ted.door_skill.values)):
            d = ted[mask]
            yy = d.open_target.values
            preds = {
                "B0_majority": np.full(len(d), maj),
                "B1_elapsed_time": (d.t.values >= a1[0]) & (d.t.values < a1[1]),
                "B2_norm_progress_oracleT": ((d.t / d["T"]).values >= a2[0]) & ((d.t / d["T"]).values < a2[1]),
            }
            b3 = []
            for ep, g in ted.groupby("episode_index"):
                pr = b3_predict(feats[ep], g.frame_index.values, *a3)
                b3.append(pd.Series(pr, index=g.index))
            preds["B3_skill_state_machine"] = pd.concat(b3).loc[d.index].values
            out_s[slice_name] = {k: metrics(yy, v) for k, v in preds.items()}
            # per-episode balanced accuracy for B3 (episode-level spread)
            out_s[slice_name]["B3_per_episode_bal_acc"] = {
                int(ep): metrics(g.open_target.values, pd.Series(preds["B3_skill_state_machine"], index=d.index).loc[g.index].values)["bal_acc"]
                for ep, g in d.groupby("episode_index")}
            # frames B3 gets wrong = the residual an image model must explain
            wrong = d[~(preds["B3_skill_state_machine"] == yy)]
            out_s[slice_name]["B3_errors"] = {"n": int(len(wrong)), "by_skill": wrong.skill.value_counts().to_dict(),
                                              "median_frames_to_flip": float(wrong.frames_to_nearest_flip.median()) if len(wrong) else None,
                                              "frac_within_15_frames_of_flip": float((wrong.frames_to_nearest_flip <= 15).mean()) if len(wrong) else None}
        res[name] = out_s
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(f"{out}/phase_baselines.json", "w"), indent=1, default=str)
    for name, r in res.items():
        print("==", name, "test", r["test_episodes"], "fitted", r["fitted"])
        for sl in ("all", "door_skill"):
            for k, v in r[sl].items():
                if k.startswith("B") and "per_episode" not in k and "errors" not in k:
                    print(f"  {sl:10s} {k:26s} acc={v['acc']:.3f} bal_acc={v['bal_acc']:.3f} F1closed={v['f1_closed']:.3f} n={v['n']}")
            print(f"  {sl:10s} B3 per-episode bal_acc {r[sl]['B3_per_episode_bal_acc']}  errors {r[sl]['B3_errors']}")


if __name__ == "__main__":
    main(*sys.argv[1:6])
