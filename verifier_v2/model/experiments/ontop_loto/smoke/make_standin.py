"""SMOKE ONLY: tiny subset of ontop_v2 + a stand-in features.pt with RANDOM embeddings (plumbing proof; numbers mean nothing).
Encoder identity copied from the real inside_v2 base features so a J-style load passes the identity check."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd, torch
V = Path('/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2')
OUT = Path(__file__).resolve().parent
s = pd.read_parquet(V / 'data_relational/ontop_v2/samples.parquet')
x = pd.read_parquet(V / 'data_relational/ontop_v2/samples_extra.parquet')
rng = np.random.default_rng(0)
# whole frame-pairs (all 4 predicates of a frame) so the subset looks like the real table; ~60 frame-pairs per task
s["fp"] = s.video_path + ":" + s.frame.astype(str) + ":" + s.args
pick = []
for t, g in s.groupby("task_id"):
    fps = g.fp.unique(); pick += list(rng.choice(fps, size=min(60, len(fps)), replace=False))
sub = s[s.fp.isin(set(pick))].drop(columns="fp").reset_index(drop=True)
sub.to_parquet(OUT / 'samples.parquet', index=False)
x[x.sample_id.isin(sub.sample_id)].to_parquet(OUT / 'samples_extra.parquet', index=False)
sha = hashlib.sha256((OUT / 'samples.parquet').read_bytes()).hexdigest()
real = torch.load(V / 'model/features/c35f132610185082/features.pt', map_location='cpu', weights_only=False)
q = sorted(sub.query_text.unique()); qi = {t: i for i, t in enumerate(q)}
g = torch.Generator().manual_seed(0)
feat = {"sample_id": list(sub.sample_id), "label": torch.tensor(sub.label.to_numpy()), "split": list(sub.split),
        "img_emb": torch.randn(len(sub), 768, generator=g), "txt_emb": torch.randn(len(q), 768, generator=g),
        "query_texts": q, "query_index": torch.tensor([qi[t] for t in sub.query_text]),
        "counterpart_texts": None, "counterpart_emb": torch.full((len(q), 768), float('nan')),
        "logit_scale_exp": real["logit_scale_exp"], "logit_bias": real["logit_bias"], "encoder": real["encoder"],
        "data_path": str(OUT / 'samples.parquet'), "data_sha256": sha, "STANDIN_RANDOM": True}
torch.save(feat, OUT / 'features_standin.pt')
print(len(sub), sub.groupby(['task_id', 'predicate', 'label']).size().to_dict(), sha[:16])
