"""Read ONLY the HDF5 metadata of remote BEHAVIOR raw demos (attributes and group structure) via HTTP range reads.

For each file: recording code version / git hash (scene_file["versions"], present only for code >= 2026-05-08,
commit 64d0c6b19), robot grasping_mode (config), demo groups, num_samples, rollback groups, state shape.
Large datasets (state, action, obs) are never read. Anonymous requests to a pinned dataset revision.

Usage: python probe_hdf5_attrs.py --repo behavior-1k/2026-challenge-rawdata --revision <sha> --out <jsonl> PATH...
       (or --paths-file FILE with one repo-relative path per line)
"""

import argparse
import json
import sys
import time
import urllib.request

import fsspec
import h5py

URL = "https://huggingface.co/datasets/{repo}/resolve/{rev}/{path}"


class CountingFile:
    """File-like wrapper counting bytes fetched through fsspec."""

    def __init__(self, f):
        self.f, self.nbytes = f, 0

    def read(self, n=-1):
        b = self.f.read(n)
        self.nbytes += len(b)
        return b

    def readinto(self, buf):  # h5py's file-like driver reads through readinto
        b = self.f.read(len(buf))
        buf[: len(b)] = b
        self.nbytes += len(b)
        return len(b)

    def __getattr__(self, k):
        return getattr(self.f, k)


def resolve(url):
    """Follow the Hub's 302 to the signed CDN URL; return (final_url, size) using a 1-byte range request."""
    req = urllib.request.Request(url, headers={"User-Agent": "dataset-inventory-script", "Range": "bytes=0-0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        size = int(r.headers["Content-Range"].split("/")[-1])
        return r.geturl(), size


def probe(fs, url):
    t0 = time.time()
    final_url, size = resolve(url)
    raw = fs.open(final_url, "rb", block_size=1 << 20, cache_type="readahead", size=size)
    cf = CountingFile(raw)
    out = {}
    with h5py.File(cf, "r") as h:
        data = h["data"]
        out["data_attrs"] = sorted(data.attrs.keys())
        out["n_episodes"] = int(data.attrs.get("n_episodes", -1))
        gh = data.attrs.get("omnigibson_git_hash")
        out["omnigibson_git_hash_attr"] = gh.decode() if isinstance(gh, bytes) else (None if gh is None else str(gh))
        try:
            scene = json.loads(data.attrs["scene_file"])
            out["scene_versions"] = scene.get("versions")
            out["scene_metadata_keys"] = sorted((scene.get("metadata") or {}).keys())
        except Exception as e:
            out["scene_file_error"] = f"{type(e).__name__}: {e}"
        try:
            cfg = json.loads(data.attrs["config"])
            out["grasping_mode"] = [r.get("grasping_mode") for r in cfg.get("robots", [])]
            out["robot_types"] = [r.get("type") for r in cfg.get("robots", [])]
        except Exception as e:
            out["config_error"] = f"{type(e).__name__}: {e}"
        demos = {}
        for k in data.keys():
            if not k.startswith("demo_"):
                continue
            g = data[k]
            demos[k] = {
                "num_samples": int(g.attrs.get("num_samples", -1)),
                "keys": sorted(g.keys()),
                "state_shape": list(g["state"].shape) if "state" in g else None,
                "state_dtype": str(g["state"].dtype) if "state" in g else None,
                "n_rollbacks": len(g["rollbacks"].keys()) if "rollbacks" in g else 0,
            }
        out["demos"] = demos
    out["bytes_read"] = cf.nbytes
    out["seconds"] = round(time.time() - t0, 2)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--paths-file")
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args()
    paths = list(a.paths)
    if a.paths_file:
        paths += [l.strip() for l in open(a.paths_file) if l.strip()]
    fs = fsspec.filesystem("http", headers={"User-Agent": "dataset-inventory-script"})
    with open(a.out, "a") as f:
        for p in paths:
            rec = {"repo": a.repo, "revision": a.revision, "path": p}
            for k in range(3):
                try:
                    rec.update(probe(fs, URL.format(repo=a.repo, rev=a.revision, path=p)))
                    rec.pop("error", None)
                    break
                except Exception as e:
                    rec["error"] = f"{type(e).__name__}: {e}"
                    time.sleep(2 * (k + 1))
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(p, rec.get("bytes_read"), rec.get("seconds"), rec.get("error", ""), flush=True)


if __name__ == "__main__":
    sys.exit(main())
