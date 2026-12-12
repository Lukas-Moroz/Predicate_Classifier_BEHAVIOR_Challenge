"""Which tasks have open/close skill annotations, and on which objects (first 8 episodes of each task)."""
import json, collections
from pathlib import Path
import pandas as pd
from fetch_meta_all import fetch
rows = []
for t in range(100):
    idx = pd.read_parquet(fetch("demos", f"meta/episodes/chunk-{t:03d}/file-000.parquet")).sort_values("episode_index").head(8)
    c = collections.Counter(); tot = 0
    for p in idx.annotation_path:
        a = json.load(open(fetch("demos", p)))
        for s in a["skill_annotation"]:
            d = "|".join(s["skill_description"])
            if "open" in d or "close" in d:
                c[(d, s["object_id"][0][0])] += 1
    rows.append({"task": t, "n_eps": len(idx), "skills": {f"{k[0]}::{k[1]}": v for k, v in c.items()}})
    print(json.dumps(rows[-1]), flush=True)
