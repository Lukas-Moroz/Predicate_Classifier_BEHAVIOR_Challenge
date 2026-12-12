import pandas as pd
V='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2'
D=V+'/grounding/detector_sets/owlv2_cfd3195b'
for d in ['open_hard','inside_v2','toggled_v1']:
    a=pd.read_parquet(f'{V}/train_sets/{d}/samples.parquet'); b=pd.read_parquet(f'{D}/{d}/samples.parquet')
    print(d,len(a),len(b),list(a.columns)==list(b.columns), (a.sample_id.values==b.sample_id.values).all())
    for c in a.columns:
        if c in b and not (a[c].astype(str).values==b[c].astype(str).values).all(): print('  differs',c,(a[c].astype(str).values!=b[c].astype(str).values).sum())
    print(' no_det',b['flags'].astype(str).str.contains('no_detection').sum(), 'new cols',[c for c in b.columns if c not in a.columns])
    e=pd.read_parquet(f'{D}/{d}/detector_extra.parquet'); print(list(e.columns))
