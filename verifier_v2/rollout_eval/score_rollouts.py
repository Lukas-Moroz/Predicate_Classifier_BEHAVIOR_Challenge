"""Score a verifier head against simulator truth on rollout frames.  ALL OUTPUT IS EXPLORATORY (PROTOCOL_V3).

  bash pyrun.sh score_rollouts.py --table tables/oracle_v1 --features features/<tag> \
      --head heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt --out scores/oracle_v1_v3joint [--latch 3:0.5 1:0 5:0.5]

Head interface (either):
  --head CKPT.pt   v3_joint format {config, state_dict, thresholds_logit{predicate: logit thr}, input:'A', encoder}; the same
                   format as v3_joint/final_eval/v3_selected.pt and heads/*.pt from fit_head.py. Input A = [i, t, i*t]
                   (train.build_inputs). A later M2 checkpoint of this format works unchanged.
  --head-callable FILE.py:FUNC   FUNC(feat: dict (features.pt), df: DataFrame aligned to feat['sample_id']) ->
                   (logits: np.ndarray [n], thresholds: {predicate: float}); use for spatial/other heads.

Per (episode, atom): frame-level metrics on VISIBLE frames with a feature (geometric visibility; see build_tables.py) vs the
logged simulator truth: accuracy, balanced accuracy (NaN if one class absent), TPR/FPR, AUROC, longest run of consecutive
false positives, rank of the positive frame(s) among the negatives; detection delay for every truth off->on (and on->off)
transition for the per-frame verifier and for the latch; latch (v3_joint/loto_v3.latch, k:delta) per-frame accuracy over ALL
frames incl. not_visible, false-positive frame rate and `false_completion` (latch ever on in an episode whose truth is never on).
Label -1 (null atom) rows are never scored. Rows without a feature (not_visible when extracted visible-only) count as
not_visible: skipped by the latch (as in v3_joint), excluded from frame metrics.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parent
V3 = V2 / "model" / "experiments" / "v3_joint"
sys.path.insert(0, str(V3))
sys.path.insert(0, str(V2 / "model"))
sys.dont_write_bytecode = True
import torch  # noqa: E402
import loto_v3 as V  # noqa: E402  (latch, imported not copied)
from common import auroc  # noqa: E402
from train import build_inputs, make_head, predict  # noqa: E402

TRAINING_STATUS = {  # task_id, predicate -> what the verifier saw (from train_sets/*, v3_joint DESIGN.md)
    (0, "toggled_on"): "TRAINED task (toggled_on training task 0, demos only; new rollout instance/viewpoints)",
    (1, "inside"): "NEVER SEEN (task 1 not in INSIDE data; can_of_soda/trash_can categories unseen)",
    (25, "open"): "TRAINED task (OPEN training task 25, demos; new instance)",
    (25, "inside"): "task 25 not in INSIDE data (tupperware+fridge appears only in task 67)",
}


def load_head(a, feat, df):
    if a.head_callable:
        f, fn = a.head_callable.rsplit(":", 1)
        spec = importlib.util.spec_from_file_location("custom_head", f)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        logits, thr = getattr(mod, fn)(feat, df)
        return np.asarray(logits, float), dict(thr), {"head": a.head_callable}
    ck = torch.load(a.head, map_location="cpu", weights_only=False)
    cfg = ck["config"]
    if ck.get("input", cfg.get("input")) != "A":
        raise ValueError("only input A heads are supported by --head; use --head-callable")
    enc = ck.get("encoder")
    if enc and {k: feat["encoder"].get(k) for k in ("model_id", "revision", "sha256")} != {k: enc.get(k) for k in ("model_id", "revision", "sha256")}:
        raise ValueError("feature encoder differs from the head's training encoder")
    x = build_inputs(feat)
    model = make_head("linear" if cfg["head"] == "linear" else "mlp", x.shape[1], {"hidden": cfg["hidden"], "dropout": cfg["dropout"]})
    model.load_state_dict(ck["state_dict"])
    logits = predict(model, x, "cpu").numpy().astype(float)
    return logits, dict(ck["thresholds_logit"]), {"head": str(a.head), "config_id": cfg["id"],
                                                    "train_rows": ck.get("train_rows"), "n_train_rows": ck.get("n_train_rows")}


def runs_of_true(b):
    best = cur = 0
    for v in b:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def transitions(y):
    """[(i, 'on'|'off')] at frame indices where the (labelled) truth changes; y has no -1 here."""
    return [(i, "on" if y[i] else "off") for i in range(1, len(y)) if y[i] != y[i - 1]]


def delays(y, state, step, vis):
    """Per truth transition: delay in logged frames/steps until `state` (0/1 per frame) equals the new truth value, searched
    over visible frames in the new-truth stretch. state/vis aligned with y."""
    out = []
    trans = transitions(y)
    for n, (i, kind) in enumerate(trans):
        end = trans[n + 1][0] if n + 1 < len(trans) else len(y)
        want = 1 if kind == "on" else 0
        prev = [j for j in range(i - 1, -1, -1) if vis[j]]
        before = int(state[prev[0]]) if prev else None
        hit = next((j for j in range(i, end) if vis[j] and state[j] == want), None)
        out.append({"kind": kind, "frame_index": int(i), "step": int(step[i]), "stretch_frames": int(end - i),
                    "state_before_transition": before, "already_new_value_before": (before == want) if before is not None else None,
                    "delay_frames": None if hit is None else int(hit - i), "delay_steps": None if hit is None else int(step[hit] - step[i]),
                    "detected": hit is not None})
    return out


def bacc(y, p):
    y, p = np.asarray(y).astype(bool), np.asarray(p).astype(bool)
    pos, neg = y.sum(), (~y).sum()
    if pos == 0 or neg == 0:
        return float("nan")
    return float(((y & p).sum() / pos + (~y & ~p).sum() / neg) / 2)


def analyse(g, thr, latches):
    g = g.sort_values("step").reset_index(drop=True)
    y_all = g.label.to_numpy()
    lab = y_all >= 0
    vis = (~g["flags"].str.contains("not_visible", regex=False)).to_numpy() & np.isfinite(g.logit.to_numpy())
    z = (g.logit - thr).to_numpy()
    pred = (z >= 0).astype(int)
    m = vis & lab
    ym, pm = y_all[m], pred[m]
    r = {"n_frames": int(len(g)), "n_labelled": int(lab.sum()), "n_visible_scored": int(m.sum()),
         "visible_fraction": float(m.sum() / max(lab.sum(), 1)), "n_pos": int(ym.sum()), "n_neg": int((1 - ym).sum()),
         "threshold_logit": float(thr), "accuracy": float((ym == pm).mean()) if m.any() else float("nan"),
         "balanced_accuracy": bacc(ym, pm) if m.any() else float("nan"),
         "tpr": float(pm[ym == 1].mean()) if (ym == 1).any() else float("nan"),
         "fpr": float(pm[ym == 0].mean()) if (ym == 0).any() else float("nan"),
         "n_fp": int(((ym == 0) & (pm == 1)).sum()), "n_tp": int(((ym == 1) & (pm == 1)).sum()),
         "auroc": auroc(ym, g.logit.to_numpy()[m]) if len(np.unique(ym)) == 2 else float("nan"),
         "max_fp_run_frames": runs_of_true((pred == 1) & vis & (y_all == 0)),
         "truth_ever_on": bool((y_all == 1).any()), "logit_mean_neg": float(g.logit[m & (y_all == 0)].mean()) if (m & (y_all == 0)).any() else float("nan")}
    if (ym == 1).any() and (ym == 0).any():  # fraction of negative visible frames scoring above each positive frame (1 = worst)
        neg = g.logit.to_numpy()[m & (y_all == 0)]
        r["pos_frame_neg_exceed_frac"] = [float((neg > l).mean()) for l in g.logit.to_numpy()[m & (y_all == 1)]][:5]
    # transitions over labelled frames (truth defined on all of them; delays use visible frames only)
    gl = g[lab].reset_index(drop=True)
    vis_l, pred_l = vis[lab], pred[lab]
    r["transitions_per_frame"] = delays(gl.label.to_numpy(), pred_l, gl.step.to_numpy(), vis_l)
    # latch
    r["latch"] = {}
    for k, d in latches:
        st = V.latch(np.nan_to_num(z, nan=0.0), vis, k, d)
        sl = st[lab]
        yl = y_all[lab]
        neg = yl == 0
        first_on = np.flatnonzero(st == 1)
        r["latch"][f"{k}:{d}"] = {
            "accuracy_all_frames": float((sl == yl).mean()), "balanced_accuracy_all_frames": bacc(yl, sl),
            "fp_frame_rate": float(sl[neg].mean()) if neg.any() else float("nan"), "n_fp_frames": int(sl[neg].sum()),
            "false_completion": bool((~(yl == 1).any()) and (sl == 1).any()),
            "first_on_step": int(g.step.iloc[first_on[0]]) if len(first_on) else None,
            "on_fraction": float(sl.mean()),
            "transitions": delays(yl, sl, gl.step.to_numpy(), np.ones(len(yl), bool))}
    g = g.assign(pred=pred, visible_scored=vis, **{f"latch_{k}_{d}": V.latch(np.nan_to_num(z, nan=0.0), vis, k, d) for k, d in latches})
    return r, g


def main(a):
    t = Path(a.table)
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    feat = torch.load(Path(a.features) / "features.pt", map_location="cpu", weights_only=False)
    df = pd.read_parquet(t / "samples.parquet").merge(
        pd.read_parquet(t / "samples_extra.parquet")[["sample_id", "run", "episode", "instance_id", "step", "atom_key"]], on="sample_id")
    ep = pd.read_parquet(t / "episodes.parquet")[["run", "episode", "success", "last_step", "end_reason"]]
    fd = pd.DataFrame({"sample_id": feat["sample_id"]})
    fdf = fd.merge(df, on="sample_id", how="left", validate="one_to_one")
    if fdf.run.isna().any():
        raise ValueError("features contain sample_ids not in the table")
    logits, thr, hinfo = load_head(a, feat, fdf)
    old_thr = dict(thr)
    if a.threshold_rule == "v2":  # opt-in; default path unchanged. Rule: THRESHOLD_RULE_V2.md (non-held-out OOF pool only)
        import thr_v2
        d = thr_v2.derive(hinfo.get("config_id"))
        thr = {**thr, **{p: v["threshold_logit"] for p, v in d.items()}}
        hinfo["threshold_rule_v2"] = d
    fd["logit"] = logits
    df = df.merge(fd, on="sample_id", how="left").merge(ep, on=["run", "episode"], how="left")
    latches = [tuple((int(k), float(d)) for k, d in [s.split(":")])[0] for s in a.latch]
    sel = json.loads((V3 / "selection.json").read_text())
    verified = {p: v["visually_verified"] for p, v in sel["visually_verified"].items()}
    per, frames = [], []
    for (run, epi, pred, args), g in df.groupby(["run", "episode", "predicate", "args"], sort=True):
        if pred not in thr:
            continue
        r, gg = analyse(g, thr[pred], latches)
        task_id = int(g.task_id.iloc[0])
        r.update({"run": run, "episode": epi, "predicate": pred, "args": args, "task_id": task_id, "task_name": g.task_name.iloc[0],
                  "instance_id": int(g.instance_id.iloc[0]), "episode_success": g.success.iloc[0], "last_step": g.last_step.iloc[0],
                  "training_status": TRAINING_STATUS.get((task_id, pred), "?")})
        per.append(r); frames.append(gg)
    out.mkdir(parents=True)
    pd.concat(frames).drop(columns=["image_path"]).to_parquet(out / "per_frame.parquet", index=False)
    (out / "per_episode_atom.json").write_text(json.dumps(per, indent=1, default=float))

    # ---- aggregate per (task, predicate): pooled visible-frame confusion over episodes
    allf = pd.concat(frames)
    allf = allf[allf.visible_scored & (allf.label >= 0)]
    agg = []
    for (tid, pred), g in allf.groupby(["task_id", "predicate"]):
        y, p = g.label.to_numpy(), g.pred.to_numpy()
        agg.append({"task_id": int(tid), "predicate": pred, "n": len(g), "n_pos": int(y.sum()), "n_neg": int((1 - y).sum()),
                    "accuracy": float((y == p).mean()), "balanced_accuracy": bacc(y, p), "fpr": float(p[y == 0].mean()) if (y == 0).any() else float("nan"),
                    "tpr": float(p[y == 1].mean()) if (y == 1).any() else float("nan"),
                    "auroc": auroc(y, g.logit.to_numpy()) if len(np.unique(y)) == 2 else float("nan"),
                    "training_status": TRAINING_STATUS.get((int(tid), pred), "?")})
    meta = {"table": str(t.resolve()), "features": str(Path(a.features).resolve()), "head": hinfo, "thresholds_logit": thr, "thresholds_logit_old": old_thr, "threshold_rule": a.threshold_rule,
            "latches_k_delta": latches, "visually_verified_per_v3_joint_selection": verified,
            "rows_in_table": len(df), "rows_with_feature": int(df.logit.notna().sum()), "EXPLORATORY": True}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, default=str))
    (out / "aggregate.json").write_text(json.dumps(agg, indent=1, default=float))
    write_md(out, per, agg, meta, latches)
    print((out / "summary.md").read_text())


def f3(x):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.3f}"


def write_md(out, per, agg, meta, latches):
    L = ["# Rollout scoring (EXPLORATORY)\n",
         "**Exploratory only.** PROTOCOL_V3: rollout/shadow-mode numbers may be reported only as exploratory unless the predicate "
         "passes the 'visually verified' rule. v3_joint selection.json verdicts: "
         + ", ".join(f"{k}={'PASS' if v else 'not verified'}" for k, v in meta["visually_verified_per_v3_joint_selection"].items()) + ".\n",
         f"head: `{meta['head']}`; thresholds (logit): {json.dumps({k: round(v, 3) for k, v in meta['thresholds_logit'].items()})}; "
         f"rows with feature {meta['rows_with_feature']}/{meta['rows_in_table']} (others = not_visible, not extracted); "
         f"latches k:delta = {', '.join(f'{k}:{d}' for k, d in latches)} (3:0.5 = v3_joint INSIDE global choice; NOT tuned for the other predicates).\n",
         "Metrics on visible (geometric) frames with a feature vs the logged simulator truth; balanced accuracy / AUROC are n/a when a class is absent.\n",
         "## Pooled per (task, predicate)\n", "| task | predicate | verifier saw | n vis frames | pos | neg | acc | bal.acc | TPR | FPR | AUROC |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in agg:
        L.append(f"| {r['task_id']} | {r['predicate']} | {r['training_status']} | {r['n']} | {r['n_pos']} | {r['n_neg']} | {f3(r['accuracy'])} | "
                 f"{f3(r['balanced_accuracy'])} | {f3(r['tpr'])} | {f3(r['fpr'])} | {f3(r['auroc'])} |")
    L += ["\n## Per episode and atom (per-frame verifier)\n",
          "| run / episode | atom | success | vis frames (of labelled) | pos | acc | bal.acc | FPR | FP frames | longest FP run | AUROC | pos-frame logit rank (frac of neg above) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in per:
        L.append(f"| {r['run']} / {r['episode']} | {r['args']} | {r['episode_success']} | {r['n_visible_scored']} ({r['n_labelled']}) | {r['n_pos']} | "
                 f"{f3(r['accuracy'])} | {f3(r['balanced_accuracy'])} | {f3(r['fpr'])} | {r['n_fp']} | {r['max_fp_run_frames']} | {f3(r['auroc'])} | "
                 f"{', '.join(f3(x) for x in r.get('pos_frame_neg_exceed_frac', [])) or 'n/a'} |")
    for k, d in latches:
        key = f"{k}:{d}"
        L += [f"\n## Latch k={k} delta={d} (all labelled frames incl. not_visible)\n",
              "| run / episode | atom | acc | bal.acc | FP frame rate | false completion | first on (step) | on fraction |", "|---|---|---|---|---|---|---|---|"]
        for r in per:
            q = r["latch"][key]
            L.append(f"| {r['run']} / {r['episode']} | {r['args']} | {f3(q['accuracy_all_frames'])} | {f3(q['balanced_accuracy_all_frames'])} | "
                     f"{f3(q['fp_frame_rate'])} | {q['false_completion']} | {q['first_on_step']} | {f3(q['on_fraction'])} |")
    L += ["\n## Truth transitions and detection delay (logged frames = 3 env steps)\n",
          "| run / episode | atom | transition | step | stretch (frames) | per-frame: state before | per-frame delay (frames / steps) | latch " + f"{latches[0][0]}:{latches[0][1]}" + " delay (frames / steps) |",
          "|---|---|---|---|---|---|---|---|"]
    key0 = f"{latches[0][0]}:{latches[0][1]}"
    for r in per:
        lt = r["latch"][key0]["transitions"]
        for tr, tl in zip(r["transitions_per_frame"], lt):
            fmt = lambda q: ("MISSED (never within the truth stretch)" if not q["detected"] else  # noqa: E731
                             f"{q['delay_frames']} / {q['delay_steps']}" + (" (ALREADY in new state before: not a detection)" if q["already_new_value_before"] else ""))
            L.append(f"| {r['run']} / {r['episode']} | {r['args']} | {tr['kind']} | {tr['step']} | {tr['stretch_frames']} | "
                     f"{tr['state_before_transition']} | {fmt(tr)} | {fmt(tl)} |")
    L.append("\nDelay = first visible frame at/after the truth change whose per-frame prediction (or latch state) equals the new truth value, "
             "within that truth stretch; 'state before' = prediction at the last visible frame before the change. Radio episodes end at success, "
             "so the on-stretch is a single frame (the terminating step).")
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", required=True)
    ap.add_argument("--features", required=True, help="feature dir containing features.pt")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--head")
    g.add_argument("--head-callable")
    ap.add_argument("--latch", nargs="+", default=["3:0.5", "1:0", "5:0.5"], help="k:delta list; the first is the headline")
    ap.add_argument("--threshold-rule", choices=["v1", "v2"], default="v1", help="v1 = checkpoint thresholds (default, old behaviour); v2 = THRESHOLD_RULE_V2.md")
    ap.add_argument("--out", required=True)
    main(ap.parse_args())
