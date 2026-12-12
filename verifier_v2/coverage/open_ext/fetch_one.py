"""Fetch the first N raw hdf5 episodes of one task at the pinned rawdata revision (coverage/open_ext proof). Usage: fetch_one.py TASK N"""
import sys
from pathlib import Path
import pandas as pd, requests
HERE = Path(__file__).resolve().parent
REV = {"rawdata": "f9d2901112993d75684223820eec70722806c2c4", "demos": "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"}
H = {"Authorization": "Bearer " + (Path.home() / ".cache/huggingface/token").read_text().strip()}
def get(group, member):
    t = HERE / "raw" / group / member
    if t.exists() and t.stat().st_size: return t
    t.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/datasets/behavior-1k/2026-challenge-{group}/resolve/{REV[group]}/{member}"
    part = t.with_suffix(t.suffix + ".part")
    with requests.get(url, headers=H, stream=True, timeout=(15, 120)) as r:
        r.raise_for_status()
        with part.open("wb") as f:
            for c in r.iter_content(2**20): f.write(c)
    part.rename(t); print("GET", member, t.stat().st_size, flush=True); return t
task, n = int(sys.argv[1]), int(sys.argv[2]); ch = f"chunk-{task:03d}"
idx = pd.read_parquet(get("demos", f"meta/episodes/{ch}/file-000.parquet")).sort_values("episode_index").head(n)
for e in idx.itertuples(): get("rawdata", f"task-{task:04d}/episode_{int(e.raw_episode_id):08d}.hdf5")
