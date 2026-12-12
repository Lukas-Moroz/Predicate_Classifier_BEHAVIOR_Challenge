"""Derive V2 thresholds (see THRESHOLD_RULE_V2.md) from the non-held-out OOF pool only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
V3 = Path(__file__).resolve().parent.parent / "model" / "experiments" / "v3_joint"
def derive(cid=None):
    sel = json.loads((V3 / "selection.json").read_text())
    cid = cid or sel["selected"]["config"]["id"]
    idx = pd.read_parquet(V3 / "pred_index.parquet")
    recs = {}
    for l in (V3 / "oof_results.jsonl").read_text().splitlines():
        if l.strip():
            r = json.loads(l)
            if r["config_id"] == cid: recs[r["task_id"]] = r
    s = np.full(len(idx), np.nan); task = idx.task_id.to_numpy()
    for t, r in recs.items():
        m = np.flatnonzero(task == t); a = np.load(V3 / "oof_preds" / r["oof_file"]); assert len(a) == len(m); s[m] = a
    u = idx.usable.to_numpy() & (idx.label.to_numpy() >= 0)
    out = {}
    for p in sorted(idx.predicate.unique()):
        m = u & (idx.predicate == p).to_numpy()
        y, sc, tk = idx.label.to_numpy()[m].astype(bool), s[m], task[m]
        prior = y.mean(); cands = np.unique(sc)
        macro = []; folds = []
        for t in np.unique(tk):
            f = tk == t
            if y[f].all() or (~y[f]).all(): continue
            pos, neg = np.sort(sc[f & y]), np.sort(sc[f & ~y])
            tpr = 1 - np.searchsorted(pos, cands, "left") / len(pos); tnr = np.searchsorted(neg, cands, "left") / len(neg)
            macro.append((tpr + tnr) / 2); folds.append(int(t))
        macro = np.mean(macro, 0)
        srt = np.sort(sc); ppr = 1 - np.searchsorted(srt, cands, "left") / len(srt)
        ok = (ppr >= 0.5 * prior) & (ppr <= 2 * prior)
        if ok.any():
            i = int(np.flatnonzero(ok)[np.argmax(macro[ok])]); how = "constrained argmax macro-BA"
        else:
            thr = float(np.quantile(sc, 1 - prior)); i = int(np.argmin(abs(cands - thr))); how = "prior quantile fallback"
        old = sel["selected"]["thresholds_logit"][p]
        j = int(np.argmin(abs(cands - old)))
        out[p] = {"threshold_logit": float(cands[i]), "old_threshold_logit": old, "how": how, "pool_prior": float(prior),
                  "n_pool": int(m.sum()), "folds": folds, "macro_ba_new": float(macro[i]), "macro_ba_at_old": float(macro[j]),
                  "pred_pos_rate_new": float(ppr[i]), "pred_pos_rate_old": float(ppr[j]), "config_id": cid}
    return out
if __name__ == "__main__":
    print(json.dumps(derive(), indent=1))
