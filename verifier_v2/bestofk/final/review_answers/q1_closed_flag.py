# EXPLORATORY: how often the truth-dependent visibility rule (rollout_eval/build_tables.py:151-154) fires in scored oracle rows
import pandas as pd
F='/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/final'
T=['batch1_20261207','batch2_20261207','trash_att4_20261208','lunch_att4_20261208','toys_new_20261208','sortcoll_20261209']
d=pd.concat([pd.read_parquet(f'{F}/scored/oracle_{t}_so400m/rows.parquet',columns=['task_name','predicate','flags']) for t in T])
d=d[d.predicate=='inside']
r=d.groupby('task_name').apply(lambda g: pd.Series({'inside_rows':len(g),'container_closed_label1':int(g['flags'].str.contains('container_closed_label1').sum()),'not_visible':int(g['flags'].str.contains('not_visible').sum())}))
open(f'{F}/review_answers/q1_closed_flag.txt','w').write(r.to_string()+'\n'); print(r.to_string())
