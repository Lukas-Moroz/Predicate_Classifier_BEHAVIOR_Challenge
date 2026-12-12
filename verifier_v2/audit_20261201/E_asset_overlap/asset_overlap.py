# Read-only audit. For each OPEN LOTO fold task (questions/A0 folds), what share of its rows (and positive rows)
# target an object MODEL (category_modelid from args) or a SCENE that also occurs in the other pool tasks?
import pandas as pd, json
V='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2'
df=pd.read_parquet(V+'/train_sets/open_v2_truth/samples.parquet',columns=['task_id','scene','args','label','split'])
a0=json.load(open(V+'/model/experiments/questions/selection_A0.json'))['visually_verified']['open']['per_fold']
folds=sorted(int(t) for t in a0)
df=df[df.task_id.isin(folds)]
df['model']=df.args.str.replace(r'_\d+$','',regex=True)  # e.g. bottom_cabinet_rhdbzv
rows=[]
for t in folds:
    te=df[df.task_id==t]; tr=df[df.task_id!=t]
    ms=set(tr.model); ss=set(tr.scene)
    pos=te[te.label==1]
    rows.append(dict(task=t, n=len(te), n_models=te.model.nunique(), scene=te.scene.iloc[0],
        rows_model_seen=round(te.model.isin(ms).mean(),3), pos_model_seen=round(pos.model.isin(ms).mean(),3) if len(pos) else None,
        scene_seen=bool(te.scene.isin(ss).all()), bacc=round(a0[str(t)]['model'],3), elapsed=round(a0[str(t)]['elapsed'],3)))
r=pd.DataFrame(rows); pd.set_option('display.width',200); print(r.to_string(index=False))
print('\nmean bacc where positives use a seen model (>=0.5):', r[r.pos_model_seen>=0.5].bacc.mean().round(3), 'n=',(r.pos_model_seen>=0.5).sum())
print('mean bacc where positives mostly unseen model (<0.5):', r[r.pos_model_seen<0.5].bacc.mean().round(3), 'n=',(r.pos_model_seen<0.5).sum())
print('scene seen in other tasks:', r.scene_seen.sum(),'/',len(r))
r.to_csv('/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/audit_20261201/E_asset_overlap/per_task.csv',index=False)
