import sys; sys.path.insert(0,'/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model')
import json, numpy as np, pandas as pd
from common import auroc
H='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding/loto_detector'
V3='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/v3_joint'
r=json.load(open(H+'/results.json'))['per_predicate']['open']
print('thresholds oracle %.2f detector %.2f'%(r['oracle']['threshold_logit'],r['detector']['threshold_logit']))
idx=pd.read_parquet(V3+'/pred_index.parquet'); C='A_mlp256_do0.5_wd0.01_ep20'
for t in [2,8,25,67,70]:
    it=idx[idx.task_id==t].copy(); it['o']=np.load(f'{V3}/oof_preds/{C}__task{t}.npy'); it['d']=np.load(f'{H}/oof_det/{C}__task{t}.npy')
    g=it[(it.predicate=='open')&it.usable&(it.role=='target')]
    print(f"task {t}: target rows {len(g)}  AUROC oracle {auroc(g.label,g.o):.3f} det {auroc(g.label,g.d):.3f} | median logit open/closed: oracle {g.o[g.label==1].median():+.1f}/{g.o[g.label==0].median():+.1f}  det {g.d[g.label==1].median():+.1f}/{g.d[g.label==0].median():+.1f}")
