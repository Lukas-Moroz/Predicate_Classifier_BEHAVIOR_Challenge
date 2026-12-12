# Read-only: questions arms, headline Q0 per-fold BA at pooled vs other-task threshold; held-out leakage check.
import sys, json
import numpy as np
Q = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/questions"
sys.path.insert(0, Q)
import loto_q as LQ
from common import best_threshold, balanced_accuracy
D = LQ.load_q(need_img=False); R, Qr = D["R"], D["Qr"]
print("rows.parquet tasks:", sorted(R.task_id.unique().tolist()))
if "split" in R.columns: print("splits:", R.split.value_counts().to_dict())
print("Qr tasks:", sorted(Qr.task_id.unique().tolist()))
recs = LQ.read_recs(Q)
for arm in ["A0", "A1", "A3"]:
    sel = json.load(open(f"{Q}/selection_{arm}.json")); cid = sel["selected"]; tasks = sel["folds_task_ids"]
    s = LQ.load_arm_oof(Q, Qr, arm, cid, tasks, recs)
    d, sc = LQ.q0_frame(Qr, R, s)
    el = sel["visually_verified"]
    print(f"== {arm} {cid}")
    for p in sorted(d.predicate.unique()):
        m = (d.predicate == p).to_numpy(); y = d.label.to_numpy()[m]; x = sc[m]; t = d.task_id.to_numpy()[m]
        thr, _ = best_threshold(y, x)
        e = el[p]["per_fold"]
        pb, ob, eb, ahead_o, ahead05 = [], [], [], 0, 0
        for tt in sorted(np.unique(t)):
            k = t == tt
            if y[k].min() == y[k].max(): continue
            tho, _ = best_threshold(y[~k], x[~k])
            a = balanced_accuracy(y[k], x[k] >= thr); b = balanced_accuracy(y[k], x[k] >= tho); ev = e[str(tt)]["elapsed"]
            pb.append(a); ob.append(b); eb.append(ev); ahead_o += b > ev; ahead05 += b >= ev + 0.05
        print(f"  {p}: folds {len(pb)} pooled {np.mean(pb):.3f} | other-task {np.mean(ob):.3f} | elapsed {np.mean(eb):.3f} | gap(other) {np.mean(ob)-np.mean(eb):+.3f} | ahead(other) {ahead_o}/{len(pb)} | ahead by>=.05 {ahead05}/{len(pb)}")
        if p == "inside": print("     inside per fold other-thr:", {int(tt): round(v, 3) for tt, v in zip(sorted(np.unique(t)), ob)})
