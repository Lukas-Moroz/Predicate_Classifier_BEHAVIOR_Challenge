"""Pre-registered slices for ontop_loto (DESIGN.md). Reads an arm's selection.json + OOF logits; writes <out>/slices.json and
<out>/slices.md. Thresholds are the selected config's per-predicate pooled-OOF thresholds (never re-tuned here).
  R: per predicate x fold: usable (primary) | stable-truth (no flicker, no offset_ambiguous) | conflicting_referent rows |
     not_visible rows. Fold 67 = clean-truth test; fold 70 = unstable-truth test (chicken/plate, needs_visual_check).
  J: same for the relational predicates + per-fold change for open/inside/toggled_on vs v3_joint/selection.json.
Usage (inside the SIF): bash pyrun.sh analyze.py --arm R|J [--out DIR] [--sources ...]"""
import argparse, json, sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ontop_patch as P  # noqa: E402
import loto_v3 as L  # noqa: E402
from common import auroc, balanced_accuracy  # noqa: E402

REL = ("ontop", "nextto", "touching")
FOLD_NOTE = {67: "clean-truth test (plates/sink)", 70: "UNSTABLE-truth test (chicken/plate, ontop flickers while carried)"}


def metrics(y, s, thr):
    if len(y) == 0:
        return {"n": 0}
    return {"n": int(len(y)), "n_pos": int(y.sum()), "bacc": balanced_accuracy(y, s >= thr) if 0 < y.sum() < len(y) else None,
            "auroc": auroc(y, s), "pred_pos_rate": float((s >= thr).mean())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["R", "J"], required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    o = L.Out(a.out or HERE / a.arm)
    sel = json.loads(o.selection.read_text())
    cid = sel["selected"]["config_id"]; thr = sel["selected"]["thresholds_logit"]
    idx = pd.read_parquet(o.pred_index)
    recs = {}
    for line in o.oof_jsonl.read_text().splitlines():
        if line.strip():
            r = json.loads(line); recs.setdefault(r["config_id"], {})[r["task_id"]] = r
    s = L.load_oof(o, idx, [cid], recs, sel["folds_task_ids"])[cid]
    fl = idx["flags"].fillna("")
    has = lambda name: fl.str.split(",").map(lambda xs: name in xs).to_numpy()  # noqa: E731
    lab = idx.label.to_numpy(); usable = idx.usable.to_numpy()
    stable = ~has("flicker") & ~has("offset_ambiguous")
    out = {"arm": a.arm, "selected": cid, "thresholds_logit": thr, "slices": {}}
    for p in [q for q in REL if q in thr]:
        for t in sorted(idx.loc[idx.predicate == p, "task_id"].unique()):
            m = (idx.predicate == p).to_numpy() & (idx.task_id == t).to_numpy() & (lab >= 0)
            row = {"fold_note": FOLD_NOTE.get(int(t), "")}
            for name, extra in (("usable_primary", usable), ("stable_truth", usable & stable),
                                ("conflicting_referent", has("conflicting_referent")), ("not_visible", has("not_visible"))):
                k = m & extra
                row[name] = metrics(lab[k], s[k], thr[p])
            out["slices"][f"{p}|task{int(t)}"] = row
    if a.arm == "J":
        v3 = json.loads((P.V3 / "selection.json").read_text())["selected"]["per_predicate"]
        cmp = {}
        for p, m in v3.items():
            if p not in sel["selected"]["per_predicate"]:
                continue
            j = sel["selected"]["per_predicate"][p]
            cmp[p] = {"v3_mean_fold_bacc": m["mean_fold_bacc"], "J_mean_fold_bacc": j["mean_fold_bacc"],
                      "v3_mean_fold_auroc": m["mean_fold_auroc"], "J_mean_fold_auroc": j["mean_fold_auroc"],
                      "per_fold_bacc_delta": {t: j["folds"][t]["bacc"] - m["folds"][t]["bacc"] for t in m["folds"]
                                              if t in j["folds"]}}
        out["interference_vs_v3_joint"] = cmp
    (o.root / "slices.json").write_text(json.dumps(out, indent=1, default=str))
    md = [f"# ontop_loto arm {a.arm}: pre-registered slices (selected `{cid}`, thresholds fixed)\n",
          "| predicate | fold | note | slice | n | pos | bal. acc | AUROC |", "|---|---|---|---|---|---|---|---|"]
    f = lambda v: "-" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.3f}"  # noqa: E731
    for key, row in out["slices"].items():
        p, t = key.split("|")
        for name in ("usable_primary", "stable_truth", "conflicting_referent", "not_visible"):
            r = row[name]
            if r.get("n"):
                md.append(f"| {p} | {t} | {row['fold_note']} | {name} | {r['n']} | {r['n_pos']} | {f(r['bacc'])} | {f(r['auroc'])} |")
    if a.arm == "J":
        md += ["\n## Interference check vs v3_joint (mean fold bal. acc / AUROC)\n", "| predicate | v3 | J | per-fold delta |", "|---|---|---|---|"]
        for p, c in out["interference_vs_v3_joint"].items():
            md.append(f"| {p} | {c['v3_mean_fold_bacc']:.3f} / {c['v3_mean_fold_auroc']:.3f} | {c['J_mean_fold_bacc']:.3f} / "
                      f"{c['J_mean_fold_auroc']:.3f} | " + ", ".join(f"{t}: {d:+.3f}" for t, d in c["per_fold_bacc_delta"].items()) + " |")
    (o.root / "slices.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
