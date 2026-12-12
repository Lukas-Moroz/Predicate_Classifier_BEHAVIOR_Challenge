"""Geometric visibility report of a table: per (run, episode, atom) fraction of logged head frames whose object (pair) projects into the
frame with the oracle visibility rule, fraction clipped, number of rows that would be extracted (visible-only), truth positives.
  bash pyrun.sh vis_summary.py tables/oracle_v1 > tables/oracle_v1/visibility.txt"""
import sys
import pandas as pd
d = pd.read_parquet(sys.argv[1] + '/samples.parquet'); x = pd.read_parquet(sys.argv[1] + '/samples_extra.parquet')
d = d.merge(x[['sample_id', 'run', 'episode']], on='sample_id')
d['vis'] = ~d['flags'].str.contains('not_visible'); d['clipped'] = d['flags'].str.contains('crop_clipped')
d['pos_vis'] = (d.label == 1) & d.vis
g = d.groupby(['run', 'episode', 'predicate', 'args']).agg(frames=('vis', 'size'), vis_frac=('vis', 'mean'), clipped_frac=('clipped', 'mean'),
                                                           truth_pos=('label', lambda s: int((s == 1).sum())), truth_pos_visible=('pos_vis', 'sum'))
print(g.round(3).to_string())
print()
t = d.groupby(['task_id', 'task_name', 'predicate']).agg(rows=('vis', 'size'), vis_rows=('vis', 'sum'), vis_frac=('vis', 'mean'), truth_pos=('label', lambda s: int((s == 1).sum())), truth_pos_visible=('pos_vis', 'sum'), null_label_rows=('label', lambda s: int((s == -1).sum())))
print(t.round(3).to_string()); print('total rows', len(d), 'visible rows (extracted by default)', int(d.vis.sum()))
