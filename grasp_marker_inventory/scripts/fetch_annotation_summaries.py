"""Stream the per-episode skill annotations of behavior-1k/2026-challenge-demos and keep a per-demo summary.

Read-only and anonymous; nothing but the summary is stored. For each episode JSON
(annotations/task-XXXX/episode_XXXXXXXX.json, the same episode ids as the raw HDF5 files):
  * counts of every skill description,
  * pickup segments ("pick up from") and the manipulated objects,
  * carry intervals: from the start of a pick-up of object X to the end of the next skill that sets X down
    (place in / place on / place on next to / place in next to / place under / insert / hang / attach /
    release / hand over), in annotation frames,
  * meta_data.task_duration (compared later with the HDF5 frame count).
Usage: python fetch_annotation_summaries.py --listing-dir DIR --revision SHA --out out.jsonl [--threads 2]
"""

import argparse
import collections
import concurrent.futures as cf
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.request

REPO = "behavior-1k/2026-challenge-demos"
URL = "https://huggingface.co/datasets/{repo}/resolve/{rev}/{path}"
SET_DOWN = {"place in", "place on", "place on next to", "place in next to", "place under", "insert", "hang",
            "attach", "release", "hand over"}


def fetch(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dataset-inventory-script"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429:  # rate limited: back off
                time.sleep(30 * (k + 1))
                continue
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def summarize(ann):
    skills = ann.get("skill_annotation") or []
    counts = collections.Counter()
    picks, carries = [], []
    seq = []
    for s in skills:
        for i, desc in enumerate(s.get("skill_description") or []):
            counts[desc] += 1
            objs = (s.get("manipulating_object_id") or [])
            obj = objs[i] if i < len(objs) else (objs[0] if objs else None)
            fd = s.get("frame_duration") or [None, None]
            seq.append((desc, obj, fd[0], fd[1]))
    for k, (desc, obj, s0, e0) in enumerate(seq):
        if desc != "pick up from":
            continue
        picks.append(obj)
        end = None
        for desc2, obj2, s1, e1 in seq[k + 1 :]:
            if desc2 in SET_DOWN and (obj2 == obj or obj2 is None):
                end = e1
                break
            if desc2 == "pick up from" and obj2 == obj:
                break
        if s0 is not None and end is not None:
            carries.append(end - s0)
    md = ann.get("meta_data") or {}
    return {
        "n_skills": len(seq),
        "skill_counts": dict(counts),
        "n_pickups": len(picks),
        "picked_objects": sorted({p for p in picks if p}),
        "n_carries_closed": len(carries),
        "carry_frames": int(sum(carries)),
        "task_duration": md.get("task_duration"),
        "valid_duration": md.get("valid_duration"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--listing-dir", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    paths = []
    for p in sorted(glob.glob(os.path.join(a.listing_dir, "task-*.json"))):
        paths += [e["path"] for e in json.load(open(p)) if e["type"] == "file" and e["path"].endswith(".json")]
    done = set()
    if os.path.exists(a.out):
        for l in open(a.out):
            r = json.loads(l)
            if "error" not in r:
                done.add(r["path"])
    todo = [p for p in sorted(paths) if p not in done]
    print(f"{len(paths)} annotation files, {len(done)} done, {len(todo)} to fetch", flush=True)

    def one(p):
        rec = {"path": p}
        try:
            rec.update(summarize(fetch(URL.format(repo=REPO, rev=a.revision, path=p))))
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {e}"
        return rec

    with cf.ThreadPoolExecutor(a.threads) as ex, open(a.out, "a") as out:
        for k, rec in enumerate(ex.map(one, todo), 1):
            out.write(json.dumps(rec) + "\n")
            if k % 500 == 0 or k == len(todo):
                out.flush()
                print(f"{k}/{len(todo)}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
