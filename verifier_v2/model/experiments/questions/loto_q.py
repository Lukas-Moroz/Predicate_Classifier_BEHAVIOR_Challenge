"""LOTO trainer on question rows (PROTOCOL.md). Imports ../v3_joint/loto_v3.py (folds-style selection, scoring, baselines,
'visually verified' rule). Subcommands (run inside the encoder SIF via run.sh):

  run      fit arms x configs x LOTO folds; resumable (oof_results.jsonl, oof/*.npy). CPU, one thread per worker.
  select   per arm: headline selection (original question, loto_v3.choose), baselines, per-question table.
  compare  A1 vs A0 headline, paired by config and selected-vs-selected.

Rows are (feature row, question text, label); the 2304-d input [img, txt, img*txt] (= train.build_inputs) is built per batch.
Held-out tasks and test_episode rows never reach rows.parquet (build_questions.py drops them).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_DIR = HERE.parents[1]
V3 = HERE.parent / "v3_joint"
sys.path.insert(0, str(MODEL_DIR))
sys.path.insert(0, str(V3))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import loto_v3 as L  # noqa: E402  (reused: choose, per_predicate_scores, loto_baselines, visually_verified, latch, flag_mask)

DATA = HERE / "data"
OOF = HERE / "oof"
FIXED = L.FIXED
ARMS = {"A0": ("Q0",), "A1": ("Q0", "Q1"), "A2": None, "A3": ("Q0", "Q6")}      # None = every question type in qrows
MIN_POS = MIN_NEG = 20                                       # PROTOCOL: a (question, fold) is scored with >=20 pos and >=20 neg
SRC_ORDER = ["open", "inside", "toggled_on"]


def log(*a):
    print(time.strftime("[%F %T]"), *a, flush=True)


def configs():
    """PROTOCOL grid: input A, head in {mlp64, mlp256}, dropout 0.5, wd 1e-2, epochs {5, 20} (ep5 = snapshot of the ep20 fit)."""
    out = [c for c in L.all_configs() if c["input"] == "A" and c["head"] in ("mlp64", "mlp256")
           and c["dropout"] == 0.5 and c["weight_decay"] == 1e-2]
    assert len(out) == 4, out
    return out


# --------------------------------------------------------------------------------------------------- data
class LazyRows:
    """x[k] -> dense [img, txt, img*txt] rows for question-row indices k (tensor / array / slice)."""

    def __init__(self, img, txt, img_idx, tid):
        self.img, self.txt, self.img_idx, self.tid = img, txt, img_idx, tid
        self.shape = (len(img_idx), 3 * img.shape[1])

    def __len__(self):
        return len(self.img_idx)

    def __getitem__(self, k):
        import torch

        i = self.img[self.img_idx[k]]
        t = self.txt[self.tid[k]]
        return torch.cat([i, t, i * t], dim=1)


def load_q(need_img=True):
    import torch
    from torch.nn import functional as F

    R = pd.read_parquet(DATA / "rows.parquet")
    Qr = pd.read_parquet(DATA / "qrows.parquet")
    q6_file = DATA / "q6_rows.parquet"
    if q6_file.exists():   # Addendum 2: appended AFTER the existing rows, so A0/A1 row order is unchanged
        Qr = pd.concat([Qr, pd.read_parquet(q6_file)[Qr.columns]], ignore_index=True)
    assert (R.row.to_numpy() == np.arange(len(R))).all()
    man = json.loads((DATA / "manifest.json").read_text())
    Qr["task_id"] = R.task_id.to_numpy()[Qr.row.to_numpy()]
    Qr["episode_id"] = R.episode_id.to_numpy()[Qr.row.to_numpy()]
    Qr["gid"], gnames = pd.factorize(Qr.group)
    D = {"R": R, "Qr": Qr, "gnames": list(gnames), "manifest": man}
    if need_img:
        parts = []
        for src in SRC_ORDER:
            s = R[R.src == src]
            feat = torch.load(man["sources"][src]["features"], map_location="cpu", weights_only=False)
            assert feat["data_sha256"] == man["sources"][src]["features_data_sha256"]
            parts.append(F.normalize(feat["img_emb"][torch.from_numpy(s.feat_row.to_numpy())].float(), dim=-1))
            del feat
        img = torch.cat(parts)
        assert len(img) == len(R) and (R.src.to_numpy() == np.repeat(SRC_ORDER, [int((R.src == s).sum()) for s in SRC_ORDER])).all()
        te = torch.load(DATA / "text_emb.pt", map_location="cpu", weights_only=False)
        emb = te["emb"].float()
        if q6_file.exists():
            q6t = torch.load(DATA / "q6_text_emb.pt", map_location="cpu", weights_only=False)
            assert q6t["offset"] == len(emb)
            emb = torch.cat([emb, q6t["emb"].float()])
        txt = F.normalize(emb, dim=-1)
        D["X"] = LazyRows(img, txt, torch.from_numpy(Qr.row.to_numpy().astype(np.int64)), torch.from_numpy(Qr.tid.to_numpy().astype(np.int64)))
        D["y"] = torch.from_numpy(Qr.label.to_numpy().astype(np.int64))
        D["g"] = torch.from_numpy(Qr.gid.to_numpy().astype(np.int64))
    return D


def arm_mask(Qr, arm):
    qt = ARMS[arm]
    return np.ones(len(Qr), bool) if qt is None else Qr.qtype.isin(qt).to_numpy()


def fold_tasks(Qr):
    """Tasks with at least one usable original-question row (= loto_v3.folds on this pool)."""
    return sorted(int(t) for t in Qr.loc[(Qr.qtype == "Q0") & Qr.train_ok, "task_id"].unique())


def pred_idx_of(Qr, arm, task):
    return np.flatnonzero(arm_mask(Qr, arm) & (Qr.task_id.to_numpy() == task))


# ------------------------------------------------------------------------------------------------ fitting
def fit_predict_q(cfg, x, y, grp, train_q0, train_aux, pred_idx, n_groups, snapshot_epochs=(), aux_seed=0):
    """loto_v3.fit_predict with (a) one pos_weight per question group, (b) per-epoch seeded sample of auxiliary rows
    (size min(#aux, #Q0)) added to all Q0 training rows. With one group and no aux rows it is the same computation."""
    import torch
    from torch.nn import functional as F

    from train import make_head, make_opt

    hcfg = {"hidden": cfg["hidden"], "dropout": cfg["dropout"], "lr": FIXED["lr"], "weight_decay": cfg["weight_decay"]}
    torch.manual_seed(FIXED["seed"])
    gen = torch.Generator().manual_seed(FIXED["seed"])
    model = make_head("linear" if cfg["head"] == "linear" else "mlp", x.shape[1], hcfg)
    opt = make_opt(model, hcfg)
    all_tr = torch.cat([train_q0, train_aux]) if len(train_aux) else train_q0
    pw = torch.ones(n_groups)
    gstat = {}
    for gi in torch.unique(grp[all_tr]).tolist():
        yy = y[all_tr][grp[all_tr] == gi].float()
        n_pos = float(yy.sum()); n_neg = float(len(yy) - n_pos)
        if n_pos == 0 or n_neg == 0:
            gstat[gi] = {"n_pos": n_pos, "n_neg": n_neg, "pos_weight": 1.0, "note": "single class in training rows"}
            continue
        pw[gi] = torch.tensor(n_neg / n_pos)
        gstat[gi] = {"n_pos": n_pos, "n_neg": n_neg, "pos_weight": float(pw[gi])}
    q0_pos = float(y[train_q0].sum())
    if q0_pos == 0 or q0_pos == len(train_q0):
        raise ValueError("Q0 training rows need both classes")
    yf = y.float()
    n_aux_epoch = min(len(train_aux), len(train_q0))

    def predict(rows, chunk=4096):
        model.eval()
        out = []
        with torch.no_grad():
            for j in range(0, len(rows), chunk):
                out.append(model(x[rows[j:j + chunk]]).flatten().float())
        return torch.cat(out).numpy() if out else np.zeros(0, np.float32)

    losses, snaps = [], {}
    for epoch in range(1, cfg["epochs"] + 1):
        model.train()
        total = 0.0
        if n_aux_epoch:
            g2 = torch.Generator().manual_seed(1000003 * (aux_seed + 1) + epoch)
            ep_idx = torch.cat([train_q0, train_aux[torch.randperm(len(train_aux), generator=g2)[:n_aux_epoch]]])
        else:
            ep_idx = train_q0
        perm = ep_idx[torch.randperm(len(ep_idx), generator=gen)]
        for b in perm.split(FIXED["batch_size"]):
            opt.zero_grad(set_to_none=True)
            loss = F.binary_cross_entropy_with_logits(model(x[b]).flatten(), yf[b], pos_weight=pw[grp[b]])
            loss.backward()
            opt.step()
            total += float(loss.detach()) * len(b)
        losses.append(total / len(ep_idx))
        if epoch in snapshot_epochs:
            snaps[epoch] = (predict(pred_idx), list(losses))
    logits = predict(pred_idx)
    return logits, model, {"train_rows_q0": int(len(train_q0)), "train_rows_aux_pool": int(len(train_aux)),
                           "aux_rows_per_epoch": int(n_aux_epoch), "group_pos_weights": {str(k): v for k, v in gstat.items()},
                           "epoch_train_loss": losses, "snapshots": snaps}


_W = {}


def _worker_init(threads):
    import torch

    from common import set_determinism

    torch.set_num_threads(threads)
    set_determinism(FIXED["seed"], "strict")
    _W.update(load_q())


def _job(args):
    import torch

    arm, cfg, task, snap = args
    Qr = _W["Qr"]
    am = arm_mask(Qr, arm)
    tr_ok = am & Qr.train_ok.to_numpy() & (Qr.task_id.to_numpy() != task)
    is_q0 = (Qr.qtype == "Q0").to_numpy()
    tr_q0 = torch.from_numpy(np.flatnonzero(tr_ok & is_q0))
    tr_aux = torch.from_numpy(np.flatnonzero(tr_ok & ~is_q0))
    te = np.flatnonzero(am & (Qr.task_id.to_numpy() == task))
    t0 = time.time()
    logits, _, info = fit_predict_q(cfg, _W["X"], _W["y"], _W["g"], tr_q0, tr_aux, torch.from_numpy(te), len(_W["gnames"]),
                                    snapshot_epochs=snap, aux_seed=0)
    info["group_names"] = _W["gnames"]
    return arm, cfg, task, te, logits, info, time.time() - t0


def cmd_run(a):
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor, as_completed

    out = Path(a.out)
    (out / "oof").mkdir(parents=True, exist_ok=True)
    jsonl = out / "oof_results.jsonl"
    D = load_q(need_img=False)
    Qr = D["Qr"]
    tasks = fold_tasks(Qr)
    if a.folds:
        tasks = [t for t in tasks if t in a.folds]
    cfgs = configs()
    by_id = {c["id"]: c for c in cfgs}
    done = set()
    if jsonl.exists():
        for line in jsonl.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if (out / "oof" / r["oof_file"]).exists():
                    done.add((r["arm"], r["config_id"], r["task_id"]))
    order = []   # priority: A0 mlp64, A1 mlp64, A0 mlp256, A1 mlp256, then A2
    for head in ("mlp64", "mlp256"):
        for arm in a.arms:
            order.append((arm, head))
    jobs = []
    fold_size = Qr[Qr.train_ok].groupby("task_id").size()
    for arm, head in order:
        c20 = next(c for c in cfgs if c["head"] == head and c["epochs"] == 20)
        c5 = by_id[c20["id"].replace("_ep20", "_ep5")]
        for t in sorted(tasks, key=lambda t: -fold_size.get(t, 0)):
            if (arm, c20["id"], t) not in done or (arm, c5["id"], t) not in done:
                jobs.append((arm, c20, t, (5,)))
    if a.limit:
        jobs = jobs[:a.limit]
    log(f"folds={tasks} arms={a.arms} jobs to run={len(jobs)} (done fits={len(done)}) workers={a.workers}")
    (out / "logs").mkdir(exist_ok=True)
    from common import runtime_info
    (out / "logs" / f"runtime_{time.strftime('%Y%m%dT%H%M%S')}.json").write_text(
        json.dumps({"runtime": runtime_info(), "args": vars(a), "configs": cfgs, "fixed": FIXED,
                    "data_manifest_sha256": D["manifest"]["outputs_sha256"]}, indent=1, default=str))
    if not jobs:
        return
    ctx = mp.get_context("spawn")
    t0 = time.time()
    lab = Qr.label.to_numpy()
    with ProcessPoolExecutor(a.workers, mp_context=ctx, initializer=_worker_init, initargs=(a.threads,)) as ex, open(jsonl, "a") as fh:
        futs = [ex.submit(_job, j) for j in jobs]
        for n, fut in enumerate(as_completed(futs), 1):
            arm, cfg, task, te, logits, info, secs = fut.result()
            snaps = info.pop("snapshots")
            outs = [(cfg, logits, info, None)]
            for ep, (lg, losses) in snaps.items():
                outs.append((by_id[cfg["id"].replace("_ep20", f"_ep{ep}")], lg, {**info, "epoch_train_loss": losses},
                             f"epoch-{ep} snapshot of the {cfg['id']} fit"))
            for c, lg, inf, derived in outs:
                name = f"{arm}__{c['id']}__task{task}.npy"
                np.save(out / "oof" / name, lg.astype(np.float32))
                q0 = (Qr.qtype.to_numpy()[te] == "Q0") & Qr.train_ok.to_numpy()[te]
                rec = {"arm": arm, "config_id": c["id"], "config": c, "task_id": task, "oof_file": name,
                       "n_pred_rows": int(len(te)), "n_q0_scored": int(q0.sum()),
                       "auroc_q0_all_predicates": __import__("common").auroc(lab[te][q0], lg[q0]),
                       "seconds": round(secs, 1), "threads": a.threads, **inf, "derived_from": derived, "fixed": FIXED,
                       "finished": time.strftime("%FT%T")}
                fh.write(json.dumps(rec) + "\n"); fh.flush(); os.fsync(fh.fileno())
                log(f"[{n}/{len(jobs)}] {arm} {c['id']} task{task}: q0 auroc(all preds)={rec['auroc_q0_all_predicates']:.3f} "
                    f"{secs:.0f}s (elapsed {time.time() - t0:.0f}s)")


# ---------------------------------------------------------------------------------------------- scoring
def read_recs(out):
    recs = {}
    jsonl = Path(out) / "oof_results.jsonl"
    for line in jsonl.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            recs.setdefault((r["arm"], r["config_id"]), {})[r["task_id"]] = r
    return recs


def load_arm_oof(out, Qr, arm, cid, tasks, recs):
    """OOF logits per question row of the arm (NaN outside the arm)."""
    s = np.full(len(Qr), np.nan)
    for t in tasks:
        ix = pred_idx_of(Qr, arm, t)
        arr = np.load(Path(out) / "oof" / recs[(arm, cid)][t]["oof_file"])
        assert len(arr) == len(ix), (arm, cid, t, len(arr), len(ix))
        s[ix] = arr
    assert np.isfinite(s[arm_mask(Qr, arm)]).all()
    return s


def q0_frame(Qr, R, s):
    m = ((Qr.qtype == "Q0") & Qr.train_ok).to_numpy()
    d = pd.DataFrame({"predicate": Qr.pred.to_numpy()[m], "label": Qr.label.to_numpy()[m], "task_id": Qr.task_id.to_numpy()[m]})
    return d, s[m]


def per_question_scores(Qr, s, arm):
    """Per question group: pooled-OOF threshold, per-fold bacc/AUROC on folds with >=20 pos and >=20 neg."""
    from common import auroc, balanced_accuracy, best_threshold

    res = {}
    am = arm_mask(Qr, arm) & Qr.train_ok.to_numpy()
    for g, ix in Qr[am].groupby("group").indices.items():
        sub = Qr[am].iloc[ix]
        y, task = sub.label.to_numpy(), sub.task_id.to_numpy()
        sc = s[am][ix]
        if y.min() == y.max():
            res[g] = {"undefined": "single class"}
            continue
        thr, pooled = best_threshold(y, sc)
        per = {}
        for t in sorted(np.unique(task)):
            mt = task == t
            npos = int(y[mt].sum()); nneg = int(mt.sum() - npos)
            if npos >= MIN_POS and nneg >= MIN_NEG:
                per[int(t)] = {"bacc": balanced_accuracy(y[mt], sc[mt] >= thr), "auroc": auroc(y[mt], sc[mt]), "n_pos": npos, "n_neg": nneg}
        res[g] = {"n": int(len(y)), "pos_rate": float(y.mean()), "threshold_logit": thr, "pooled_oof_bacc": pooled,
                  "pooled_auroc": auroc(y, sc), "n_folds_scored": len(per),
                  "mean_fold_bacc": float(np.mean([v["bacc"] for v in per.values()])) if per else None,
                  "mean_fold_auroc": float(np.mean([v["auroc"] for v in per.values()])) if per else None, "folds": per}
    return res


def near_rim(Qr, R, s, thr):
    """PROTOCOL Addendum 2: inside head at its headline threshold. Truth-0 usable rows: near-rim (-0.05<=margin<=0) split by item_held
    vs other truth-0 rows, false-alarm rates; recall on truth-1 rows; per fold with >=20 rows."""
    held = pd.read_parquet(DATA / "held_rows.parquet").set_index("row").item_held if (DATA / "held_rows.parquet").exists() else None
    m0 = ((Qr.group == "Q0|inside") & Qr.train_ok).to_numpy()
    sub = Qr[m0]
    y = sub.label.to_numpy(); mg = R.cavity_margin_m.to_numpy()[sub.row.to_numpy()]
    rim = (y == 0) & (mg >= -0.05) & (mg <= 0)
    hd = held.reindex(sub.row.to_numpy()).to_numpy(bool) if held is not None else np.zeros(len(sub), bool)
    pos = s[m0] >= thr
    task = sub.task_id.to_numpy()
    rate = lambda m: float(pos[m].mean()) if m.any() else None  # noqa: E731
    per = {int(t): {"n_rim": int((rim & (task == t)).sum()), "fpr_rim": rate(rim & (task == t))}
           for t in np.unique(task) if (rim & (task == t)).sum() >= MIN_POS}
    return {"n_rim": int(rim.sum()), "fpr_rim": rate(rim), "n_rim_held": int((rim & hd).sum()), "fpr_rim_held": rate(rim & hd),
            "n_rim_not_held": int((rim & ~hd).sum()), "fpr_rim_not_held": rate(rim & ~hd),
            "n_other_truth0": int(((y == 0) & ~rim).sum()), "fpr_other_truth0": rate((y == 0) & ~rim),
            "recall_inside_truth1": rate(y == 1), "n_truth1": int((y == 1).sum()), "per_fold_rim": per}


def cmd_select(a):
    from common import write_json

    out = Path(a.out)
    D = load_q(need_img=False)
    R, Qr = D["R"], D["Qr"]
    tasks = fold_tasks(Qr)
    recs = read_recs(out)
    pool = R[R.usable].copy()
    pool["predicate"] = pool.src
    ep_max = R.groupby(["src", "task_id", "episode_id"]).t_seconds.transform("max").replace(0, np.nan)
    pool["t_norm"] = (R.t_seconds / ep_max).fillna(0.0)[R.usable]
    pool["score_zeroshot_pair"] = np.nan; pool["score_zeroshot_sigmoid"] = np.nan   # not part of this experiment
    base = L.loto_baselines(pool)
    arms = a.arms
    allres = {}
    for arm in arms:
        rows = []
        for c in configs():
            if any(t not in recs.get((arm, c["id"]), {}) for t in tasks):
                log(f"{arm} {c['id']}: incomplete, skipped")
                continue
            s = load_arm_oof(out, Qr, arm, c["id"], tasks, recs)
            d0, s0 = q0_frame(Qr, R, s)
            pp = L.per_predicate_scores(d0, s0)
            rows.append({"config_id": c["id"], "config": c, "macro_bacc": float(np.mean([v["mean_fold_bacc"] for v in pp.values()])),
                         "macro_auroc": float(np.mean([v["mean_fold_auroc"] for v in pp.values()])), "per_predicate": pp,
                         "per_question": per_question_scores(Qr, s, arm),
                         "near_rim_inside": near_rim(Qr, R, s, pp["inside"]["threshold_logit"])})
        if not rows:
            continue
        rows, tied, tied_auc, chosen, strict = L.choose(rows, "macro_bacc", "macro_auroc")
        vv = L.visually_verified(chosen["per_predicate"], {p: b["elapsed_time_norm"] for p, b in base.items()})
        allres[arm] = {"arm": arm, "n_configs_complete": len(rows), "folds_task_ids": tasks, "selected": chosen["config_id"],
                       "macro_bacc": chosen["macro_bacc"], "macro_auroc": chosen["macro_auroc"], "n_tied_primary": len(tied),
                       "visually_verified": vv, "baselines_loto": {p: {k: b[k]["mean_fold_bacc"] for k in ("majority", "elapsed_time_norm", "phase_lookup")}
                                                                  for p, b in base.items()},
                       "ranking": rows}
        write_json(out / f"selection_{arm}.json", allres[arm])
        log(f"{arm}: selected {chosen['config_id']} macro bacc {chosen['macro_bacc']:.4f} auroc {chosen['macro_auroc']:.4f}; "
            f"complete configs {len(rows)}; per predicate " + ", ".join(f"{p} {v['mean_fold_bacc']:.3f}" for p, v in chosen["per_predicate"].items()))
    write_select_md(out, allres, base)


def write_select_md(out, allres, base):
    L_ = ["# Selection per arm (headline = original question; LOTO; one pooled-OOF threshold per predicate)\n"]
    for arm, r in allres.items():
        L_.append(f"\n## {arm}: selected `{r['selected']}` (macro bacc {r['macro_bacc']:.3f}, macro AUROC {r['macro_auroc']:.3f}; "
                  f"{r['n_configs_complete']} configs complete)\n")
        L_.append("| predicate | folds | model bacc / AUROC | elapsed bacc | majority | gap vs elapsed | folds ahead | visually verified |")
        L_.append("|---|---|---|---|---|---|---|---|")
        sel = next(x for x in r["ranking"] if x["config_id"] == r["selected"])
        for p, m in sel["per_predicate"].items():
            v = r["visually_verified"][p]
            L_.append(f"| {p} | {m['n_folds']} | {m['mean_fold_bacc']:.3f} / {m['mean_fold_auroc']:.3f} | {base[p]['elapsed_time_norm']['mean_fold_bacc']:.3f} "
                      f"| {base[p]['majority']['mean_fold_bacc']:.3f} | {v['gap']:+.3f} | {v['folds_ahead']}/{v['n_folds']} (need {v['folds_needed']}) | "
                      f"{'YES' if v['visually_verified'] else 'no'} |")
        L_.append("\n| config | macro bacc | macro AUROC | " + " | ".join(sel["per_predicate"]) + " |")
        L_.append("|---|---|---|" + "---|" * len(sel["per_predicate"]))
        for x in r["ranking"]:
            L_.append(f"| {x['config_id']} | {x['macro_bacc']:.3f} | {x['macro_auroc']:.3f} | " + " | ".join(f"{x['per_predicate'][p]['mean_fold_bacc']:.3f}" for p in sel["per_predicate"]) + " |")
        nr = sel["near_rim_inside"]
        L_.append(f"\nInside at the headline threshold: false-alarm rate near-rim (-0.05<=cavity_margin<=0, truth 0) {nr['fpr_rim']:.3f} "
                  f"(n={nr['n_rim']}; held {nr['n_rim_held']}, not held {nr['n_rim_not_held']}) vs other truth-0 rows {nr['fpr_other_truth0']:.3f} "
                  f"(n={nr['n_other_truth0']}); recall on truth-1 {nr['recall_inside_truth1']:.3f}; per fold rim {nr['per_fold_rim']}")
        L_.append("\nPer question (selected config; mean fold bacc / AUROC over scored folds, base rate):\n")
        L_.append("| question group | rows | pos rate | scored folds | bacc | AUROC | pooled AUROC |")
        L_.append("|---|---|---|---|---|---|---|")
        for g, q in sorted(sel["per_question"].items()):
            if "undefined" in q:
                L_.append(f"| {g} | – | – | – | {q['undefined']} | | |")
            elif q["n_folds_scored"]:
                L_.append(f"| {g} | {q['n']} | {q['pos_rate']:.3f} | {q['n_folds_scored']} | {q['mean_fold_bacc']:.3f} | {q['mean_fold_auroc']:.3f} | {q['pooled_auroc']:.3f} |")
            else:
                L_.append(f"| {g} | {q['n']} | {q['pos_rate']:.3f} | 0 | not scored (no eligible fold) | | {q['pooled_auroc']:.3f} |")
    (out / "selection.md").write_text("\n".join(L_) + "\n")
    print("\n".join(L_))


def cmd_compare(a):
    """First arm minus second arm (default A1 - A0): headline original-question LOTO bacc paired by config, plus near-rim inside false alarms."""
    out = Path(a.out)
    X, Y = a.pair
    sx = json.loads((out / f"selection_{X}.json").read_text()); sy = json.loads((out / f"selection_{Y}.json").read_text())
    rx = {x["config_id"]: x for x in sx["ranking"]}; ry = {x["config_id"]: x for x in sy["ranking"]}
    L_ = [f"# {X} minus {Y}: headline original-question LOTO balanced accuracy, and inside near-rim false alarms\n",
          f"{Y} selected `{sy['selected']}`, {X} selected `{sx['selected']}`.\n",
          f"| config | predicate | {Y} | {X} | {X}-{Y} | folds {X} ahead |", "|---|---|---|---|---|---|"]
    res = {}
    for cid in sorted(set(rx) & set(ry)):
        for p in ry[cid]["per_predicate"]:
            fy, fx = ry[cid]["per_predicate"][p]["folds"], rx[cid]["per_predicate"][p]["folds"]
            ahead = sum(fx[t]["bacc"] > fy[t]["bacc"] for t in fy)
            d = rx[cid]["per_predicate"][p]["mean_fold_bacc"] - ry[cid]["per_predicate"][p]["mean_fold_bacc"]
            L_.append(f"| {cid} | {p} | {ry[cid]['per_predicate'][p]['mean_fold_bacc']:.3f} | {rx[cid]['per_predicate'][p]['mean_fold_bacc']:.3f} | {d:+.3f} | {ahead}/{len(fy)} |")
            res[f"{cid}|{p}"] = {"delta": d, "ahead": ahead, "n": len(fy)}
        d = rx[cid]["macro_bacc"] - ry[cid]["macro_bacc"]
        L_.append(f"| {cid} | **macro** | {ry[cid]['macro_bacc']:.3f} | {rx[cid]['macro_bacc']:.3f} | {d:+.3f} | |")
    L_.append(f"\nSelected vs selected: macro {sx['macro_bacc']:.3f} - {sy['macro_bacc']:.3f} = {sx['macro_bacc'] - sy['macro_bacc']:+.3f}")
    L_.append(f"\n## Inside false-alarm rate on the near-rim slice (truth 0, -0.05<=cavity_margin<=0) at each arm's own headline threshold\n")
    L_.append(f"| config | {Y} rim FPR | {X} rim FPR | {Y} other-truth0 FPR | {X} other-truth0 FPR | {Y} recall | {X} recall | rim folds {X} lower (of scored) |")
    L_.append("|---|---|---|---|---|---|---|---|")
    for cid in sorted(set(rx) & set(ry)):
        ny, nx = ry[cid]["near_rim_inside"], rx[cid]["near_rim_inside"]
        folds = sorted(set(ny["per_fold_rim"]) & set(nx["per_fold_rim"]), key=int)
        lower = sum(nx["per_fold_rim"][t]["fpr_rim"] < ny["per_fold_rim"][t]["fpr_rim"] for t in folds)
        L_.append(f"| {cid} | {ny['fpr_rim']:.3f} (n={ny['n_rim']}) | {nx['fpr_rim']:.3f} | {ny['fpr_other_truth0']:.3f} | {nx['fpr_other_truth0']:.3f} | "
                  f"{ny['recall_inside_truth1']:.3f} | {nx['recall_inside_truth1']:.3f} | {lower}/{len(folds)} |")
        res[f"{cid}|near_rim"] = {"fpr_rim": [ny["fpr_rim"], nx["fpr_rim"]], "folds_lower": lower, "folds_scored": len(folds)}
    (out / f"compare_{X}_{Y}.md").write_text("\n".join(L_) + "\n")
    (out / f"compare_{X}_{Y}.json").write_text(json.dumps(res, indent=1))
    print("\n".join(L_))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "select", "compare"])
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--arms", nargs="+", default=["A0", "A1"], choices=list(ARMS))
    ap.add_argument("--workers", type=int, default=11)
    ap.add_argument("--threads", type=int, default=1, help="torch threads per worker (the running interactive job used 1; sbatch uses 3)")
    ap.add_argument("--pair", nargs=2, default=["A1", "A0"], help="compare: X Y -> X minus Y")
    ap.add_argument("--folds", type=int, nargs="*", default=None, help="smoke: restrict to these task ids")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    {"run": cmd_run, "select": cmd_select, "compare": cmd_compare}[a.cmd](a)
