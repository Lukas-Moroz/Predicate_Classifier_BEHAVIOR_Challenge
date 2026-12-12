"""Fetch (pinned revision) the per-task episode index for all 100 tasks and the annotation of every listed episode
of tasks we inspect. Reuses files already present in sibling folders (read-only lookup). Usage: fetch_meta_all.py [--annotations] [tasks...]"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
HERE = Path(__file__).resolve().parents[1]
V = HERE.parent
REV = {"rawdata": "f9d2901112993d75684223820eec70722806c2c4", "demos": "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"}
TOK = (Path.home() / ".cache/huggingface/token").read_text().strip()
H = {"Authorization": f"Bearer {TOK}"}

def fetch(group, member):
    for root in (V/"data", V/"data_relational", V/"data_state", HERE):
        p = root/"raw"/group/member
        if p.is_file() and p.stat().st_size: return p
    t = HERE/"raw"/group/member
    t.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/datasets/behavior-1k/2026-challenge-{group}/resolve/{REV[group]}/{member}"
    with requests.get(url, headers=H, stream=True, timeout=(15, 120)) as r:
        r.raise_for_status()
        part = t.with_suffix(t.suffix+".part")
        with part.open("wb") as f:
            for c in r.iter_content(2**20): f.write(c)
        part.rename(t)
    return t

if __name__ == "__main__":
    ann = "--annotations" in sys.argv
    tasks = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(100)
    def one(t):
        try:
            idx = pd.read_parquet(fetch("demos", f"meta/episodes/chunk-{t:03d}/file-000.parquet"))
            if ann:
                for p in idx.sort_values("episode_index").annotation_path.head(8): fetch("demos", p)
            return t, len(idx), None
        except Exception as e:
            return t, 0, repr(e)
    with ThreadPoolExecutor(8) as ex:
        for t, n, e in ex.map(one, tasks): print(t, n, e or "", flush=True)
