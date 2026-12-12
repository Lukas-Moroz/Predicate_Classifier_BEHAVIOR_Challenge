# Read-only: recompute per-fold BA with threshold chosen on OTHER tasks (excl. test task) for ontop_loto arms.
import json, sys
import numpy as np, pandas as pd
EXP = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/ontop_loto"
def best_threshold(y, s):
    y = np.asarray(y).astype(bool); s = np.asarray(s, float)
    c = np.concatenate([np.unique(s), [np.inf]]); pos, neg = np.sort(s[y]), np.sort(s[~y])
    if len(pos) == 0 or len(neg) == 0: return 0.5, float("nan")
    b = ((1 - np.searchsorted(pos, c, "left")/len(pos)) + np.searchsorted(neg, c, "left")/len(neg))/2
    i = int(np.argmax(b)); return float(c[i]), float(b[i])
def ba(y, p):
    y = y.astype(bool); return 0.5*(p[y].mean() + (~p[~y]).mean())
for arm in sys.argv[1:]:
    sel = json.load(open(f"{EXP}/{arm}/selection.json")); cid = sel["selected"]["config_id"]
    idx = pd.read_parquet(f"{EXP}/{arm}/pred_index.parquet")
    recs = {}
    for l in open(f"{EXP}/{arm}/oof_results.jsonl"):
        if l.strip():
            r = json.loads(l); recs.setdefault(r["config_id"], {})[r["task_id"]] = r
    s = np.full(len(idx), np.nan); ta = idx.task_id.to_numpy()
    for t in sel["folds_task_ids"]:
        k = np.flatnonzero(ta == t); a = np.load(f"{EXP}/{arm}/oof_preds/{recs[cid][t]['oof_file']}"); assert len(a) == len(k); s[k] = a
    fl = idx["flags"].fillna("").str.split(",")
    stable = ~fl.map(lambda x: "flicker" in x or "offset_ambiguous" in x).to_numpy()
    u = idx.usable.to_numpy() & (idx.label.to_numpy() >= 0)
    print(f"== arm {arm} config {cid}; tasks in pred_index: {sorted(idx.task_id.unique().tolist())}")
    for p in sorted(idx.predicate[u].unique()):
        m = u & (idx.predicate == p).to_numpy(); y = idx.label.to_numpy()[m]; sc = s[m]; tt = ta[m]; st = stable[m]
        thr, _ = best_threshold(y, sc)
        out = []
        for t in sorted(np.unique(tt)):
            te = tt == t
            if te.sum() == 0 or y[te].min() == y[te].max(): continue
            tho, _ = best_threshold(y[~te], sc[~te])
            r = f"t{t}: pooled {ba(y[te], sc[te] >= thr):.3f} | other-task-thr {ba(y[te], sc[te] >= tho):.3f}"
            ks = te & st
            if p in ("ontop","nextto","touching") and ks.sum() and 0 < y[ks].sum() < ks.sum():
                r += f" | stable other-thr {ba(y[ks], sc[ks] >= tho):.3f} (n={ks.sum()})"
            out.append(r)
        print(f"  {p}: " + "; ".join(out))
