# Read-only METADATA check (no labels, no model scores): do held-out tasks use scenes / object models seen in the pool?
import pandas as pd, glob
V='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2'
for f in [V+'/train_sets/open_v2_truth/samples.parquet', V+'/train_sets/open_v2_truth/samples_extra.parquet']:
    df=pd.read_parquet(f,columns=['task_id','scene','args','split'])
    df['model']=df.args.str.replace(r'_\d+$','',regex=True)
    print(f.split('/')[-1], 'splits:', df.split.value_counts().to_dict())
    ho=df[df.task_id.isin([11,82,83,86])]; pool=df[~df.task_id.isin([11,82,83,86])]
    for t,g in ho.groupby('task_id'):
        print(' heldout task',t,'rows',len(g),'scene',g.scene.unique().tolist(),'scene in pool',g.scene.isin(set(pool.scene)).all(),
              'models',g.model.nunique(),'share rows w/ model in pool',round(g.model.isin(set(pool.model)).mean(),3))
    print(' pool scenes:', pool.groupby('scene').task_id.nunique().to_dict())
