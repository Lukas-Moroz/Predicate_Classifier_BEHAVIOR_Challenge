"""Size ablation from existing spatial LOTO OOF outputs: identical config id, base vs so400m encoder.
Pooled = one threshold on all pool OOF logits; strict = per-fold threshold chosen on the other folds. No held-out rows."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
V = Path(__file__).resolve().parents[1]; M = V / "model"; sys.path.insert(0, str(M))
from common import best_threshold, balanced_accuracy, auroc
R = M / "experiments/spatial_loto/runs"; ENC = {"base": R / "siglip-base-p16-384", "so400m": R / "siglip-so400m-p14-384"}

def load(d):
    idx = pd.read_parquet(d / "pred_index.parquet"); assert not idx.split.eq("test_heldout_task").any()
    recs = {}
    for l in (d / "oof_results.jsonl").read_text().splitlines():
        if l.strip():
            r = json.loads(l); recs.setdefault(r["config_id"], {})[int(r["task_id"])] = r
    return idx, recs

def scores(d, idx, recs, cid):
    s = np.full(len(idx), np.nan); task = idx.task_id.to_numpy()
    for t in np.unique(task):
        sel = np.flatnonzero(task == t); a = np.load(d / "oof_preds" / recs[cid][int(t)]["oof_file"]); assert len(a) == len(sel); s[sel] = a
    assert np.isfinite(s).all(); return s

def evalp(y, s, task):
    thr = best_threshold(y, s)[0]; pooled, strict, au = {}, {}, {}
    for t in sorted(np.unique(task)):
        m = task == t
        pooled[int(t)] = balanced_accuracy(y[m], s[m] >= thr)
        strict[int(t)] = balanced_accuracy(y[m], s[m] >= best_threshold(y[~m], s[~m])[0])
        au[int(t)] = auroc(y[m], s[m])
    return pooled, strict, au

L = {e: load(d) for e, d in ENC.items()}
ib, isb = L["base"][0], L["so400m"][0]
assert (ib.sample_id.values == isb.sample_id.values).all() if "sample_id" in ib else len(ib) == len(isb)
cids = sorted(set(L["base"][1]) & set(L["so400m"][1]))
out = {}
for cid in cids:
    S = {e: scores(ENC[e], L[e][0], L[e][1], cid) for e in ENC}
    idx = ib; u = idx.usable.to_numpy(); res = {}
    for p in sorted(idx[u].predicate.unique()):
        m = u & (idx.predicate == p).to_numpy(); y = idx.label.to_numpy()[m].astype(int); task = idx.task_id.to_numpy()[m]
        r = {}
        for e in ENC:
            po, st, au = evalp(y, S[e][m], task)
            r[e] = {"pooled": float(np.mean(list(po.values()))), "strict": float(np.mean(list(st.values()))), "auroc": float(np.mean(list(au.values()))), "per_fold_strict": st, "per_fold_auroc": au}
        r["so400m_ahead_strict"] = int(sum(r["so400m"]["per_fold_strict"][t] > r["base"]["per_fold_strict"][t] for t in r["base"]["per_fold_strict"]))
        r["so400m_ahead_auroc"] = int(sum(r["so400m"]["per_fold_auroc"][t] > r["base"]["per_fold_auroc"][t] for t in r["base"]["per_fold_auroc"]))
        r["folds"] = len(r["base"]["per_fold_strict"]); res[p] = r
    out[cid] = res; print(cid, flush=True)
(Path(__file__).parent / "size_ablation.json").write_text(json.dumps(out, indent=1))
