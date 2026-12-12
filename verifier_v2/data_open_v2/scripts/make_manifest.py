"""manifest.json: sha256 of every input (files under raw/, symlinks followed, with HF source URL at the pinned revision;
USD asset files read), the existing dataset reused unchanged, and every output. Usage: make_manifest.py"""
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import DATA, OLD

REV = {"demos": "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2", "rawdata": "f9d2901112993d75684223820eec70722806c2c4"}
ZIP = "9f0d57d465726976ed98138d3f8b8ca3e2186775"
ASSETS = Path("/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets/objects")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()

def rec(p, rel, src=None):
    return {"path": rel, "bytes": p.stat().st_size, "sha256": sha(p), **({"source": src} if src else {})}

out = {"revisions": {"behavior-1k/2026-challenge-demos": REV["demos"], "behavior-1k/2026-challenge-rawdata": REV["rawdata"],
                     "behavior-1k/zipped-datasets": ZIP}, "downloaded": [], "asset_usd_read": [], "reused_existing_dataset": [], "outputs": []}
for p in sorted((DATA / "raw").rglob("*")):
    if not p.is_file() or p.name.endswith(".part"): continue
    rel = p.relative_to(DATA / "raw")
    if rel.parts[0] in REV:
        src = f"https://huggingface.co/datasets/behavior-1k/2026-challenge-{rel.parts[0]}/resolve/{REV[rel.parts[0]]}/{Path(*rel.parts[1:])}"
    else:
        src = f"https://huggingface.co/datasets/behavior-1k/zipped-datasets/resolve/{ZIP}/behavior-1k-assets-3.7.2rc1.zip (member)"
    r = rec(p, "raw/" + str(rel), src); r["symlink_to_sibling_folder"] = str(p.resolve()) if p.is_symlink() else None
    out["downloaded"].append(r)
for m in json.load(open(DATA / "work/models.json")):
    for u in ASSETS.glob(f"*/{m}/usd/{m}.encrypted.usd"):
        out["asset_usd_read"].append(rec(u, str(u)))
        mm = u.parent.parent / "misc/metadata.json"; out["asset_usd_read"].append(rec(mm, str(mm)))
for n in ("samples.parquet", "samples_extra.parquet"):
    out["reused_existing_dataset"].append(rec(OLD / n, f"../data/{n}"))
for p in [DATA / "samples.parquet", DATA / "samples_extra.parquet", DATA / "work/samples_new_only.parquet",
          DATA / "work/samples_extra_new_only.parquet", *sorted((DATA / "evidence").glob("*.json*")), *sorted((DATA / "scripts").glob("*"))]:
    if p.is_file(): out["outputs"].append(rec(p, str(p.relative_to(DATA))))
out["total_downloaded_bytes"] = sum(f["bytes"] for f in out["downloaded"])
json.dump(out, open(DATA / "manifest.json", "w"), indent=1)
print(len(out["downloaded"]), "input files", out["total_downloaded_bytes"] / 1e9, "GB")
