"""Phase-1 CPU scan: for each challenge task, fetch the FIRST raw hdf5 episode (pinned rawdata revision) and record
OmniGibson/asset versions, length, and for every grounded goal atom the scene object name + category + model
(objects_info.init_info). Tells which tasks need archived 3.7.2rc1 USDs for replay/geometry and which objects a
label builder must handle. Usage: scan_raw.py TASK [TASK ...]  -> raw_scan/scan_<task>.json (idempotent).
Labels are NOT computed here (held-out tasks are only scanned for metadata)."""
import json, sys
from pathlib import Path
import h5py, pandas as pd, requests
C = Path(__file__).resolve().parent
REV = {"rawdata": "f9d2901112993d75684223820eec70722806c2c4", "demos": "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"}
H = {"Authorization": "Bearer " + (Path.home() / ".cache/huggingface/token").read_text().strip()}
ATOMS = json.load(open(C / "goal_atoms.json"))
def get(group, member):
    t = C / "raw_scan" / group / member
    if t.exists() and t.stat().st_size: return t
    t.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/datasets/behavior-1k/2026-challenge-{group}/resolve/{REV[group]}/{member}"
    part = t.with_suffix(t.suffix + ".part")
    with requests.get(url, headers=H, stream=True, timeout=(15, 300)) as r:
        r.raise_for_status()
        with part.open("wb") as f:
            for c in r.iter_content(2**20): f.write(c)
    part.rename(t); return t
for task in map(int, sys.argv[1:]):
    out = C / "raw_scan" / f"scan_{task}.json"
    if out.exists(): continue
    try:
        idx = pd.read_parquet(get("demos", f"meta/episodes/chunk-{task:03d}/file-000.parquet")).sort_values("episode_index")
        e = idx.iloc[0]
        raw = get("rawdata", f"task-{task:04d}/episode_{int(e.raw_episode_id):08d}.hdf5")
        with h5py.File(raw, "r") as f:
            d = f["data"]; sc = json.loads(d.attrs["scene_file"])
            i2n = sc["metadata"]["task"]["inst_to_name"]; init = sc["objects_info"]["init_info"]
            n_steps = int(d.attrs["n_steps"])
        objs = {}
        for a in ATOMS[str(task)]["atoms"]:
            for inst in a[2:]:
                n = i2n.get(inst); ii = init.get(n, {}).get("args", {}) if n else {}
                objs[inst] = {"name": n, "category": ii.get("category"), "model": ii.get("model")}
        rec = {"task": task, "task_id": ATOMS[str(task)]["task_id"], "episode": int(e.raw_episode_id), "raw_bytes": raw.stat().st_size,
               "n_steps": n_steps, "versions": sc.get("versions"), "n_meta_episodes": len(idx),
               "mean_len": float(idx.length.mean()), "goal_objects": objs,
               "unresolved": sorted(k for k, v in objs.items() if v["name"] is None)}
    except Exception as ex:
        rec = {"task": task, "error": repr(ex)}
    out.write_text(json.dumps(rec, indent=1)); print(task, "ok" if "error" not in rec else rec["error"], flush=True)
