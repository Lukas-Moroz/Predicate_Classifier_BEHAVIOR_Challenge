"""Fetch the public file listings (names, sizes, LFS sha256) of the BEHAVIOR raw-demo datasets on Hugging Face.

Metadata only: uses the anonymous Hub tree API (no token sent, no file content downloaded). Saves the raw API
responses (one JSON per task directory) so the inventory is reproducible from a fixed snapshot.

Usage: python fetch_hf_listings.py --out-dir <dir> [--repos behavior-1k/2026-challenge-rawdata ...]
"""

import argparse
import json
import os
import time
import urllib.request

API = "https://huggingface.co/api/datasets/{repo}/tree/main/{path}?expand=true"
INFO = "https://huggingface.co/api/datasets/{repo}"


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dataset-inventory-script"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode()), r.headers.get("Link")
        except Exception as e:  # transient network errors: retry with backoff
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def list_dir(repo, path):
    """All entries of one directory, following pagination cursors."""
    items, url = [], API.format(repo=repo, path=path)
    while url:
        page, link = get(url)
        items += page
        url = None
        if link and 'rel="next"' in link:
            url = link.split(";")[0].strip("<> ")
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    ap.add_argument(
        "--repos", nargs="+", default=["behavior-1k/2026-challenge-rawdata", "behavior-1k/2025-challenge-rawdata"]
    )
    args = ap.parse_args()
    for repo in args.repos:
        d = os.path.join(args.out_dir, repo.replace("/", "__"))
        os.makedirs(d, exist_ok=True)
        info, _ = get(INFO.format(repo=repo))
        with open(os.path.join(d, "_repo_info.json"), "w") as f:
            json.dump({k: info.get(k) for k in ("id", "sha", "lastModified", "createdAt")}, f, indent=1)
        top = list_dir(repo, "")
        with open(os.path.join(d, "_root.json"), "w") as f:
            json.dump(top, f, indent=1)
        n = 0
        for e in top:
            if e.get("type") == "directory":
                items = list_dir(repo, e["path"])
                with open(os.path.join(d, e["path"].replace("/", "__") + ".json"), "w") as f:
                    json.dump(items, f, indent=1)
                n += sum(1 for x in items if x.get("type") == "file")
        print(f"{repo}: revision {info.get('sha')} -> {n} files in {sum(e.get('type') == 'directory' for e in top)} dirs")


if __name__ == "__main__":
    main()
