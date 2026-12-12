# Sensitivity (NOT pre-registered): threshold chosen on the other 3 folds' OOF logits instead of pooled OOF incl. the test fold.
import sys, numpy as np, pandas as pd
from pathlib import Path
EXP=Path(sys.argv[1]); sys.path.insert(0, str(EXP.parents[1]))
from common import best_threshold, balanced_accuracy
sub=pd.read_parquet(EXP/"plan/subset.parquet"); pos={int(r):i for i,r in enumerate(sub.row)}
y=sub.label.to_numpy(); task=sub.task_id.to_numpy(); fold=sub.fold.to_numpy()
def asm(pairs):
    s=np.full(len(sub),np.nan)
    for rows,lg in pairs:
        ii=[i for i,r in enumerate(rows) if int(r) in pos]; s[[pos[int(rows[i])] for i in ii]]=lg[ii]
    return s
M={}
for n in ("b1","b2"): M[n]=asm([(np.load(EXP/f"runs/baseline/fold{k}/test_rows.npy"),np.load(EXP/f"runs/baseline/fold{k}/{n}_logits.npy")) for k in range(4)])
for ep in (1,2,3): M[f"ft_lr1e-5_ep{ep}"]=asm([(np.load(EXP/f"runs/main/last4_lr1e-5/fold{k}/test_rows.npy"),np.load(EXP/f"runs/main/last4_lr1e-5/fold{k}/logits_ep{ep}.npy")) for k in range(4)])
res={}
for n,s in M.items():
    per={}
    for k in range(4):
        thr,_=best_threshold(y[fold!=k], s[fold!=k])
        for t in np.unique(task[fold==k]):
            mk=task==t; per[int(t)]=balanced_accuracy(y[mk], s[mk]>=thr)
    res[n]=per
    fm=[np.mean([per[t] for t in np.unique(task[fold==k])]) for k in range(4)]
    print(n, "mean task bacc (other-fold thr) %.4f"%np.mean(list(per.values())), "folds", [round(x,3) for x in fm])
ts=sorted(res["b2"])
for n in ("ft_lr1e-5_ep1","ft_lr1e-5_ep3"):
    d=np.array([res[n][t]-res["b2"][t] for t in ts]); rng=np.random.default_rng(0); bs=d[rng.integers(0,len(d),(10000,len(d)))].mean(1)
    print(n,"- b2: %.4f CI [%.4f, %.4f] tasks ahead %d/24"%(d.mean(),*np.percentile(bs,[2.5,97.5]),(d>0).sum()))
