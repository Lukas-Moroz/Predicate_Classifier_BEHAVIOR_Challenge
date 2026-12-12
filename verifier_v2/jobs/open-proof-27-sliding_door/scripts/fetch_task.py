"""Fetch, at pinned revisions, everything one new task needs: episode index, annotations, raw hdf5, per-episode data parquet,
RGB mp4 and head-depth mp4 files. Files already present in sibling folders are SYMLINKED (read-only reuse), others downloaded.
Usage: fetch_task.py TASK"""
import sys
from pathlib import Path
import pandas as pd, requests
sys.path.insert(0, str(Path(__file__).parent))
from tasks_config import HERE, n_eps
V = HERE.parents[1]  # coverage/open_v3: verifier_v2
REV = {"rawdata": "f9d2901112993d75684223820eec70722806c2c4", "demos": "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"}
H = {"Authorization": "Bearer " + (Path.home() / ".cache/huggingface/token").read_text().strip()}
VK = "videos/observation.rgb.zed_link_camera_0"
DK = "videos/observation.depth_linear.zed_link_camera_0"

def get(group, member):
    t = HERE / "raw" / group / member
    if t.exists() and t.stat().st_size: return t
    t.parent.mkdir(parents=True, exist_ok=True)
    for root in ("coverage/open_v3", "data", "data_open_v2", "data_relational", "data_state"):
        p = V / root / "raw" / group / member
        if p.is_file() and p.stat().st_size:
            if t.is_symlink(): t.unlink()
            t.symlink_to(p); return t
    url = f"https://huggingface.co/datasets/behavior-1k/2026-challenge-{group}/resolve/{REV[group]}/{member}"
    part = t.with_suffix(t.suffix + ".part")
    with requests.get(url, headers=H, stream=True, timeout=(15, 120)) as r:
        r.raise_for_status()
        with part.open("wb") as f:
            for c in r.iter_content(2**20): f.write(c)
        exp = r.headers.get("content-length")
        if exp is not None and part.stat().st_size != int(exp): raise OSError("incomplete " + member)
    part.rename(t); print("GET", group, member, t.stat().st_size, flush=True)
    return t

if __name__ == "__main__":
    task = int(sys.argv[1]); ch = f"chunk-{task:03d}"
    idx = pd.read_parquet(get("demos", f"meta/episodes/{ch}/file-000.parquet")).sort_values("episode_index").head(n_eps(task))
    for e in idx.itertuples():
        get("rawdata", f"task-{task:04d}/episode_{int(e.raw_episode_id):08d}.hdf5")
        get("demos", e.annotation_path)
    for key, suf in (("data", "parquet"), (VK, "mp4"), (DK, "mp4")):
        for i in sorted(set(idx[f"{key}/file_index"])): get("demos", f"{key}/{ch}/file-{int(i):03d}.{suf}")
    print("task", task, "ok", len(idx), "episodes", flush=True)
