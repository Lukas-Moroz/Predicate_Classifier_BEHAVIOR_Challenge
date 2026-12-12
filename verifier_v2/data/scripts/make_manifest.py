"""Write data/manifest.json: every input file (new downloads under raw/ and the pilot's reused task-0008 inputs) with
size, sha256 and source URL at the pinned revision; plus sha256 of the produced outputs. Usage: make_manifest.py"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.path[0])
from common import DATA, PILOT, episodes  # noqa: E402

RAW_REV = "f9d2901112993d75684223820eec70722806c2c4"
DEM_REV = "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"
ZIP_REV = "9f0d57d465726976ed98138d3f8b8ca3e2186775"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def url(p):
    p = Path(p).resolve()
    for root, repo, rev in [(DATA / "raw/demos", "2026-challenge-demos", DEM_REV),
                            (PILOT / "data/demos", "2026-challenge-demos", DEM_REV),
                            (DATA / "raw/rawdata", "2026-challenge-rawdata", RAW_REV)]:
        try:
            rel = p.relative_to(root.resolve())
            if rel.parts[0] == "info.json":
                rel = Path("meta/info.json")
            return f"https://huggingface.co/datasets/behavior-1k/{repo}/resolve/{rev}/{rel}"
        except ValueError:
            pass
    if p.parent == (PILOT / "data/raw").resolve():
        return f"https://huggingface.co/datasets/behavior-1k/2026-challenge-rawdata/resolve/{RAW_REV}/task-0008/{p.name}"
    if "asset_versions" in str(p):
        return f"https://huggingface.co/datasets/behavior-1k/zipped-datasets/resolve/{ZIP_REV}/behavior-1k-assets-3.7.2rc1.zip (member)"
    return None


def main():
    files = sorted(p for p in (DATA / "raw").rglob("*") if p.is_file() and not p.name.endswith(".part"))
    e8 = episodes(8, 10)
    pilot = [PILOT / "data/demos/info.json", PILOT / "data/demos/meta/episodes/chunk-008/file-000.parquet",
             PILOT / "data/demos/data/chunk-008/file-000.parquet",
             PILOT / "data/demos/videos/observation.rgb.zed_link_camera_0/chunk-008/file-000.mp4",
             PILOT / "data/demos/videos/observation.depth_linear.zed_link_camera_0/chunk-008/file-000.mp4",
             PILOT / "data/demos/videos/observation.depth_linear.zed_link_camera_0/chunk-008/file-001.mp4",
             PILOT / "data/splits.json"]
    pilot += [Path(p) for p in e8.ann_path] + [PILOT / f"data/raw/episode_{int(r):08d}.hdf5" for r in e8.raw_episode_id]
    assets = sorted((DATA / "evidence").glob("usd_open_meta_*.json"))
    out = {"revisions": {"behavior-1k/2026-challenge-demos": DEM_REV, "behavior-1k/2026-challenge-rawdata": RAW_REV,
                         "behavior-1k/zipped-datasets": ZIP_REV},
           "local_assets": "/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets (VERSION 3.9.0; read in place, not copied)",
           "downloaded": [], "reused_from_pilot_readonly": [], "outputs": []}
    for p in files:
        out["downloaded"].append({"path": str(p.relative_to(DATA)), "bytes": p.stat().st_size, "sha256": sha(p), "source": url(p)})
    for p in pilot:
        out["reused_from_pilot_readonly"].append({"path": str(p.resolve()), "bytes": p.stat().st_size, "sha256": sha(p), "source": url(p)})
    for p in [DATA / "samples.parquet", DATA / "samples_extra.parquet", *assets]:
        if p.exists():
            out["outputs"].append({"path": str(p.relative_to(DATA)), "bytes": p.stat().st_size, "sha256": sha(p)})
    out["total_downloaded_bytes"] = sum(f["bytes"] for f in out["downloaded"])
    json.dump(out, open(DATA / "manifest.json", "w"), indent=1)
    print(len(out["downloaded"]), "downloaded files,", out["total_downloaded_bytes"] / 1e9, "GB;",
          len(out["reused_from_pilot_readonly"]), "pilot files")


if __name__ == "__main__":
    main()
