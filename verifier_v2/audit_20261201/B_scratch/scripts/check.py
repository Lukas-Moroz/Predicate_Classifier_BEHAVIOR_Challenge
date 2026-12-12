import json, sys, numpy as np, pandas as pd
from pathlib import Path
EXP=Path(sys.argv[1]); SP=Path(sys.argv[2])
pm=json.loads((EXP/"plan/PLAN.json").read_text()); sub=pd.read_parquet(EXP/"plan/subset.parquet")
print("heldout", pm["heldout_tasks"], "tasks_per_fold", pm["tasks_per_fold"])
H=set(int(t) for t in pm["heldout_tasks"])
print("subset tasks ∩ heldout:", set(sub.task_id.unique()) & H, "n tasks", sub.task_id.nunique())
r2t = dict(zip(sub.row.astype(int), sub.task_id.astype(int)))
for p in sorted(list((EXP/"runs/main").glob("*/fold*/test_rows.npy"))+list((EXP/"runs/baseline").glob("fold*/test_rows.npy"))):
    tr=np.load(p); insub=[int(r) for r in tr if int(r) in r2t]
    print(p.relative_to(EXP), len(tr), "in-subset", len(insub), "tasks", sorted(set(r2t[r] for r in insub)))
# baseline test rows include rows outside subset -> check those via full table? print not-in-subset count only
for p in sorted((EXP/"runs/main").glob("*/fold*/log.jsonl")):
    recs=[json.loads(l) for l in open(p)]
    tr=[r for r in recs if r["type"]=="train"]
    losses=np.array([r["loss"] for r in tr]); sc=[r["scale"] for r in tr]
    print(p.parent.relative_to(EXP), "n", len(tr), "finite", np.isfinite(losses).all(), "loss first/last", round(losses[0],4), round(losses[-1],4),
          "scale min/max", min(sc), max(sc), "peak", max(r.get("peak_alloc_gib",0) for r in tr), "img/s med", round(float(np.median([r["img_per_s"] for r in tr])),1))
for p in sorted((EXP/"runs/main").glob("*/fold*/logits_ep*.npy")):
    a=np.load(p); 
    if not np.isfinite(a).all(): print("NONFINITE", p)
print("all logits finite checked")
R=json.loads((SP/"results_main/results.json").read_text())
M=R["models"]
for n in ["b1","b2","elapsed_time_norm","last4_lr1e-5_ep0","last4_lr1e-5_ep1","last4_lr1e-5_ep2","last4_lr1e-5_ep3"]:
    print(n, {k: round(v,4) for k,v in M[n]["fold_bacc"].items()}, "AUROC", round(M[n]["mean_task_auroc"],4), "pooled", round(M[n]["pooled_bacc"],4))
sel="last4_lr1e-5_ep1"
tasks=sorted(M[sel]["per_task"], key=int)
d=[(t, M[sel]["per_task"][t]["fold"], round(M[sel]["per_task"][t]["bacc"]-M["b2"]["per_task"][t]["bacc"],3), round(M[sel]["per_task"][t]["bacc"],3), M[sel]["per_task"][t]["n"], M[sel]["per_task"][t]["n_pos"]) for t in tasks]
print("per-task sel-b2:", sorted(d, key=lambda x:x[2]))
print("evaluated task ids", tasks, "∩heldout", set(int(t) for t in tasks)&H)
