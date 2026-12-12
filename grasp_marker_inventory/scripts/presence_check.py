"""Remote, read-only presence check for the serialized assisted-grasp marker in BEHAVIOR raw HDF5 demos.

Reads only: HDF5 metadata/attributes, the small `action` and `state_size` datasets of each demo group, and a
few individual `state` rows (the `state` dataset is stored contiguous and uncompressed, so one row is one HTTP
range read of state_dim*4 bytes). Never downloads whole files, never writes to them.

Logic (OmniGibson robots/robot.py):
  * Gripper-close action intervals guide sampling for the 23-D R1Pro layout. The expected
    gripper indices are 14 (left) and 22 (right), with 1.0 as fully open. Action context
    alone cannot rule out a serialized grasp in an uninspected row.
  * Code that serializes grasps writes the marker on EVERY frame with an active grasp.
  Status per demo group:
    marker_present     a structurally validated marker block was found (exact positive)
    no_close_command   no gripper-close candidates under the assumed action layout (inconclusive)
    no_marker_probed   gripper closed at some frames, but none of the probed frames held a marker
                       (inconclusive; needs a full scan to be certain)
Usage: python presence_check.py --repo R --revision SHA --paths-file F --out results.jsonl [--workers 16]
"""

import argparse
import hashlib
import json
import multiprocessing as mp
import os
import sys
import time
import urllib.request

import numpy as np

URL = "https://huggingface.co/datasets/{repo}/resolve/{rev}/{path}"
AG_MAGIC = np.float32(1e8 + 123456)
AG_BLOCK = 19
GRIP = (14, 22)
OPEN = 1.0
MAX_PROBES = 32


def omnigibson_uuid(name):
    return int(np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)))


def valid_block(row, i, size):
    if i + AG_BLOCK > min(size, len(row)):
        return None
    b = row[i : i + AG_BLOCK].astype(np.float64)
    if not np.isfinite(b).all():
        return None
    arm, uuid, link, jt = b[1], b[2], b[3], b[18]
    if arm not in (0.0, 1.0) or jt not in (0.0, 1.0):
        return None
    if uuid != np.floor(uuid) or not (0 <= uuid < 1e8) or link != np.floor(link) or link < 0:
        return None
    if abs(np.linalg.norm(b[7:11]) - 1) > 1e-3 or abs(np.linalg.norm(b[14:18]) - 1) > 1e-3:
        return None
    return int(arm), int(uuid), int(link), int(jt)


def resolve(url):
    req = urllib.request.Request(url, headers={"User-Agent": "dataset-inventory-script", "Range": "bytes=0-0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.geturl(), int(r.headers["Content-Range"].split("/")[-1])


def probe_frames(closed):
    """Middle frames of closed-gripper runs, longest runs first."""
    idx = np.flatnonzero(closed)
    if len(idx) == 0:
        return []
    splits = np.flatnonzero(np.diff(idx) > 1) + 1
    runs = sorted(np.split(idx, splits), key=len, reverse=True)
    frames = [int(r[len(r) // 2]) for r in runs]
    # then spread extra probes over the longest runs
    for r in runs[:8]:
        frames += [int(r[k]) for k in np.linspace(0, len(r) - 1, 5).astype(int)]
    seen, out = set(), []
    for f in frames:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out[:MAX_PROBES]


def check_group(fs, final_url, grp, objects, max_probes=MAX_PROBES, parallel=False):
    import json as _json

    if "state" not in grp:
        return {"status": "stub_no_state", "keys": sorted(grp.keys())}
    st = grp["state"]
    T, S = st.shape
    res = {"frames": int(T), "state_dim": int(S)}
    if "action" not in grp:  # e.g. a 1-frame stub group holding only the initial state
        res.update(status="stub_no_action", keys=sorted(grp.keys()))
        return res
    sizes = grp["state_size"][()]
    act = grp["action"][()]
    if act.ndim != 2 or act.shape[1] != 23:
        res["status"] = "unexpected_action_dim"
        return res
    # Older recordings store T-1 actions for T states (state[t] precedes action[t]). A closing command at action t
    # can produce a grasp visible in state t+1, so mark both neighbouring state frames as candidates.
    a_closed = np.zeros(act.shape[0], bool)
    for i in GRIP:
        a_closed |= act[:, i] < OPEN - 1e-6
    res["action_rows"] = int(act.shape[0])
    closed = np.zeros(T, bool)
    n = min(T, len(a_closed))
    closed[:n] |= a_closed[:n]
    m = min(T - 1, len(a_closed))
    closed[1 : m + 1] |= a_closed[:m]
    res["close_command_frames"] = int(closed.sum())
    if not closed.any():
        res["status"] = "no_close_command"
        return res
    frames = probe_frames(closed)[:max_probes]
    res["probe_frames"] = []
    res["status"] = "no_marker_probed"
    off = st.id.get_offset()
    frame_bytes = S * st.dtype.itemsize
    # One probe first preserves the inexpensive path for positives. Additional rows are
    # independent ranges and can be fetched together while preserving examination order.
    batches = (frames[:1], frames[1:]) if parallel else ([frame] for frame in frames)
    for batch in batches:
        if not batch:
            continue
        if off is None or st.dtype.itemsize != 4:
            rows = [st[t] for t in batch]
        else:
            starts = [off + t * frame_bytes for t in batch]
            if len(batch) == 1:
                responses = [fs.cat_file(final_url, start=starts[0], end=starts[0] + frame_bytes)]
            else:
                responses = fs.cat_ranges([final_url] * len(batch), starts, [n + frame_bytes for n in starts])
            rows = []
            for response in responses:
                if isinstance(response, Exception):
                    raise response
                if len(response) != frame_bytes:
                    raise ValueError("Incomplete state row range")
                rows.append(np.frombuffer(response, dtype=st.dtype))
        for t, row in zip(batch, rows):
            res["probe_frames"].append(t)
            hits = np.flatnonzero(row[: int(sizes[t])] == AG_MAGIC)
            for c in hits:
                v = valid_block(row, int(c), int(sizes[t]))
                if not v:
                    continue
                name = objects.get(v[1], (None,))[0]
                if name is None and "transitions" in grp.attrs:
                    for tr in _json.loads(grp.attrs["transitions"]).values():
                        for info in tr.get("objects", {}).get("add", []):
                            n = info.get("args", {}).get("name")
                            if n and omnigibson_uuid(n) == v[1]:
                                name = n
                res.update(
                    status="marker_present", first_hit_frame=t, hit_arm=v[0], hit_object=name,
                    hit_joint="SphericalJoint" if v[3] else "FixedJoint", probes_used=len(res["probe_frames"]),
                )
                return res
    res["probes_used"] = len(frames)
    return res


def work(args):
    repo, rev, path = args
    import fsspec
    import h5py

    t0 = time.time()
    rec = {"path": path}
    for attempt in range(3):
        try:
            final_url, size = resolve(URL.format(repo=repo, rev=rev, path=path))
            fs = fsspec.filesystem("http", headers={"User-Agent": "dataset-inventory-script"})
            f = fs.open(final_url, "rb", block_size=1 << 18, cache_type="readahead", size=size)
            with h5py.File(f, "r") as h:
                data = h["data"]
                scene = json.loads(data.attrs["scene_file"])
                objects = {
                    omnigibson_uuid(n): (n, i.get("args", {}).get("category"))
                    for n, i in scene["objects_info"]["init_info"].items()
                }
                rec["og_version"] = (scene.get("versions") or {}).get("omnigibson", {}).get("version")
                cfg = json.loads(data.attrs["config"])
                rec["grasping_mode"] = ";".join(str(r.get("grasping_mode")) for r in cfg.get("robots", []))
                demos = sorted((k for k in data if k.startswith("demo_")), key=lambda k: int(k.split("_")[1]))
                rec["n_demo_groups"] = len(demos)
                rec["groups"] = {}
                for d in demos:
                    g = data[d]
                    r = check_group(fs, final_url, g, objects)
                    r["n_rollbacks"] = len(g["rollbacks"]) if "rollbacks" in g else 0
                    rec["groups"][d] = r
                rec["replayed_group"] = demos[-1]
            rec.pop("error", None)
            break
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {e}"
            time.sleep(3 * (attempt + 1))
    rec["seconds"] = round(time.time() - t0, 2)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--paths-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    paths = [l.strip() for l in open(a.paths_file) if l.strip()]
    done = set()
    if os.path.exists(a.out):  # resumable
        for l in open(a.out):
            r = json.loads(l)
            if "error" not in r:
                done.add(r["path"])
    todo = [p for p in paths if p not in done]
    print(f"{len(paths)} paths, {len(done)} already done, {len(todo)} to check", flush=True)
    with mp.get_context("spawn").Pool(a.workers) as pool, open(a.out, "a") as out:
        for k, rec in enumerate(pool.imap_unordered(work, [(a.repo, a.revision, p) for p in todo]), 1):
            out.write(json.dumps(rec) + "\n")
            out.flush()
            if k % 250 == 0 or k == len(todo):
                print(f"{k}/{len(todo)} done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
