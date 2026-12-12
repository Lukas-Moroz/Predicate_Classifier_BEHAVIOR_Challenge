import json, numpy as np
from pathlib import Path
d = json.load(open("size_ablation.json"))
fam = lambda c: c.split("_")[0]
L = ["# Size ablation: SigLIP base (768-d) vs so400m (1152-d), everything else fixed", "",
     "Source: existing spatial LOTO OOF logits (model/experiments/spatial_loto/runs/*), 50 identical config ids per encoder, same folds/rows/labels. "
     "Pool only (no held-out rows). pooled = one threshold over all pool OOF logits (optimistic); strict = per-fold threshold from the other folds. "
     "Mean over LOTO folds. 'ahead' = folds where so400m > base. Post-hoc sensitivity analysis, not a pre-registered test.", ""]
preds = sorted(next(iter(d.values())).keys())
L += ["## Summary over all 50 configs (median of per-config differences so400m - base)", "",
      "| predicate | folds | median d strict bacc | configs so400m better (strict) | median d AUROC | configs so400m better (AUROC) |", "|---|---|---|---|---|---|"]
summ = {}
for p in preds:
    ds = [d[c][p]["so400m"]["strict"] - d[c][p]["base"]["strict"] for c in d]
    da = [d[c][p]["so400m"]["auroc"] - d[c][p]["base"]["auroc"] for c in d]
    summ[p] = (np.median(ds), sum(x > 0 for x in ds), np.median(da), sum(x > 0 for x in da))
    L.append(f"| {p} | {d[next(iter(d))][p]['folds']} | {np.median(ds):+.3f} | {sum(x>0 for x in ds)}/{len(ds)} | {np.median(da):+.3f} | {sum(x>0 for x in da)}/{len(da)} |")
L += ["", "## By input family (median over configs in family)", "",
      "| family | predicate | n cfg | base strict | so400m strict | base AUROC | so400m AUROC |", "|---|---|---|---|---|---|---|"]
for f in sorted({fam(c) for c in d}):
    cs = [c for c in d if fam(c) == f]
    for p in preds:
        g = lambda e, k: np.median([d[c][p][e][k] for c in cs])
        L.append(f"| {f} | {p} | {len(cs)} | {g('base','strict'):.3f} | {g('so400m','strict'):.3f} | {g('base','auroc'):.3f} | {g('so400m','auroc'):.3f} |")
L += ["", "## Reference configs (exact pairs)", "", "| config | predicate | base pooled/strict/AUROC | so400m pooled/strict/AUROC | so400m ahead strict / AUROC (folds) |", "|---|---|---|---|---|"]
for c in ["G_mlp256_do0.5_wd0.01_ep20", "GC_mlp64_do0.5_wd0.01_ep20", "S4_mlp256_do0.5_wd0.01_ep20"]:
    for p in preds:
        r = d[c][p]; b, s = r["base"], r["so400m"]
        L.append(f"| {c} | {p} | {b['pooled']:.3f} / {b['strict']:.3f} / {b['auroc']:.3f} | {s['pooled']:.3f} / {s['strict']:.3f} / {s['auroc']:.3f} | {r['so400m_ahead_strict']}/{r['folds']} / {r['so400m_ahead_auroc']}/{r['folds']} |")
L += ["", "G = pooled image x text (v3_joint input; base G_mlp256 reproduces v3_joint). GC = G + 2 zero-shot scalars (M2 winner family). S2/S4 = patch grids; C suffix = + scalars; AT/ATC = attention over cells.", ""]
L += ["## Answer", ""]
for p in preds:
    m, n, ma, na = summ[p]
    L.append(f"- {p}: strict bacc median {m:+.3f} (so400m better in {n}/50 configs); AUROC median {ma:+.3f} ({na}/50).")
open("size_ablation.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[-6:]))
