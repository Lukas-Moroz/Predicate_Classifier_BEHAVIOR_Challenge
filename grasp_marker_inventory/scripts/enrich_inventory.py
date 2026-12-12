"""Resume the two 2026 inventories with additional evidence, using separate JSONL journals."""
import argparse
import concurrent.futures as futures
import fcntl
import json
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request

import fetch_annotation_summaries as annotations

BASE = Path(__file__).resolve().parent.parent
EVIDENCE = BASE / "evidence"
RAW = "behavior-1k/2026-challenge-rawdata"
DEMO = "behavior-1k/2026-challenge-demos"
RAW_REV = "f9d2901112993d75684223820eec70722806c2c4"
ANN_REV = "4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"


def records(path):
    """Prefer successful attempts and tolerate an interrupted trailing write."""
    out = {}
    if Path(path).exists():
        with open(path) as source:
            for line in source:
                try:
                    row = json.loads(line)
                except ValueError:
                    if line.endswith("\n"):
                        raise
                    break
                if "error" not in row or row["path"] not in out:
                    out[row["path"]] = row
    return out


def expected(kind):
    if kind == "markers":
        return (EVIDENCE / "all_2026_rawdata_paths.txt").read_text().splitlines()
    directory = EVIDENCE / "hf_listings/behavior-1k__2026-challenge-demos__annotations"
    return [
        entry["path"]
        for listing in sorted(directory.glob("task-*.json"))
        for entry in json.loads(listing.read_text())
        if entry["type"] == "file" and entry["path"].endswith(".json")
    ]


def annotation_record(job):
    path, previous = job
    url = annotations.URL.format(repo=DEMO, rev=ANN_REV, path=path)
    request = urllib.request.Request(url, headers={"User-Agent": "dataset-inventory-script"})
    with urllib.request.urlopen(request, timeout=60) as response:
        ann = json.load(response)
    return summarize_annotation(path, previous, ann)


def summarize_annotation(path, previous, ann):
    if not isinstance(ann, dict):
        raise ValueError("Missing annotation JSON")
    summary = previous or annotations.summarize(ann)
    return {
        **summary, "path": path, "revision": ANN_REV,
        "segments": ann.get("skill_annotation") or [],
        "annotation_metadata": ann.get("meta_data") or {},
        "checkpoint_summary_reused": previous is not None,
    }


def local_annotation_records(directory, paths, prior):
    command = ["git", f"--git-dir={directory}", "cat-file", "--batch"]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
        for path in paths:
            process.stdin.write(f"{ANN_REV}:{path}\n".encode())
            process.stdin.flush()
            header = process.stdout.readline().split()
            if len(header) != 3 or header[1] != b"blob":
                raise ValueError(f"Missing pinned Git blob for {path}")
            payload = process.stdout.read(int(header[2]))
            if process.stdout.read(1) != b"\n":
                raise ValueError(f"Incomplete pinned Git blob for {path}")
            row = summarize_annotation(path, prior.get(path), json.loads(payload))
            row["annotation_git_blob"] = header[0].decode()
            yield row
        process.stdin.close()
        if process.wait() != 0:
            raise RuntimeError("git cat-file failed")


def marker_record(job):
    import fsspec
    import h5py
    import presence_check as probe

    path, previous = job
    url, size = probe.resolve(probe.URL.format(repo=RAW, rev=RAW_REV, path=path))
    fs = fsspec.filesystem("http", headers={"User-Agent": "dataset-inventory-script"})
    with fs.open(url, "rb", block_size=1 << 16, cache_type="readahead", size=size) as raw, h5py.File(raw, "r") as h:
        data = h["data"]
        scene = json.loads(data.attrs["scene_file"])
        version = (scene.get("versions") or {}).get("omnigibson") or {}
        commit = data.attrs.get("omnigibson_git_hash")
        if isinstance(commit, bytes):
            commit = commit.decode()
        cfg = json.loads(data.attrs["config"])
        robot_configs = cfg.get("robots") or []
        names = sorted(scene["objects_info"]["init_info"])
        objects = {probe.omnigibson_uuid(name): (name,) for name in names}
        demos = sorted((k for k in data if k.startswith("demo_")), key=lambda k: int(k.split("_")[1]))
        groups = {}
        for name in demos:
            group = data[name]
            saved = (previous or {}).get("groups", {}).get(name)
            if saved is not None:
                result = dict(saved, probe_source="original_checkpoint")
                if "state" in group and result.get("frames") != group["state"].shape[0]:
                    raise ValueError(f"Checkpoint frame count disagrees for {name}")
            else:
                result = probe.check_group(fs, url, group, objects, max_probes=6, parallel=True)
                result["probe_source"] = "range_sampling"
            transitions = json.loads(group.attrs.get("transitions", "{}"))
            result.update(
                num_samples=int(group.attrs["num_samples"]) if "num_samples" in group.attrs else None,
                n_rollbacks=len(group["rollbacks"]) if "rollbacks" in group else 0,
                transition_frames=sorted(int(key) for key in transitions),
                transition_object_names=sorted({
                    entry["args"]["name"]
                    for transition in transitions.values()
                    for entry in transition.get("objects", {}).get("add", [])
                    if entry.get("args", {}).get("name")
                }),
            )
            groups[name] = result
        return {
            "path": path, "revision": RAW_REV, "og_version": version.get("version"),
            "og_scene_version_metadata": version, "og_recording_git_hash": commit,
            "grasping_mode": [robot.get("grasping_mode") for robot in robot_configs],
            "robot_types": [robot.get("type") for robot in robot_configs], "groups": groups,
            "replayed_group": demos[-1] if demos else None, "scene_object_names": names,
        }


def run_job(fn, job):
    try:
        return fn(job)
    except Exception as exc:
        # CDN errors may include signed URLs. Preserve only the type and relevant HTTP headers.
        error = {"path": job[0], "error": type(exc).__name__}
        if isinstance(exc, urllib.error.HTTPError):
            error["http_status"] = exc.code
            if exc.code == 429:
                header = exc.headers.get("Retry-After", "")
                error["retry_after"] = int(header) if header.isdecimal() else 300
        return error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["markers", "annotations"])
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--requests-per-second", type=float, default=4)
    parser.add_argument("--retry-passes", type=int, default=3)
    parser.add_argument("--annotation-git-dir", type=Path, help="Read annotation blobs from a local pinned Git snapshot")
    args = parser.parse_args()
    if min(args.requests_per_second, args.workers, args.retry_passes) <= 0:
        parser.error("Worker count, rate and retry passes must be positive")
    kind = args.kind
    if args.annotation_git_dir and kind != "annotations":
        parser.error("--annotation-git-dir requires annotations mode")
    checkpoint = EVIDENCE / (
        "presence_check_2026_rawdata.jsonl" if kind == "markers" else "annotation_summaries_2026_demos.jsonl"
    )
    journal = args.out or EVIDENCE / f"enriched_{kind}.jsonl"
    if journal.resolve() == checkpoint.resolve() or journal.resolve() in {
        (EVIDENCE / name).resolve()
        for name in ("presence_check_2026_rawdata.jsonl", "annotation_summaries_2026_demos.jsonl")
    }:
        parser.error("Choose an output separate from the original checkpoints")
    prior = {p: r for p, r in records(checkpoint).items() if "error" not in r}
    manifest = expected(kind)
    if len(manifest) != 20000 or len(set(manifest)) != 20000:
        raise ValueError(f"{kind}: expected exactly 20,000 unique manifest paths")
    fn = marker_record if kind == "markers" else annotation_record
    executor = futures.ProcessPoolExecutor if kind == "markers" else futures.ThreadPoolExecutor
    options = {}
    if kind == "markers":
        import multiprocessing
        options["mp_context"] = multiprocessing.get_context("spawn")
    with open(journal, "a+", buffering=1) as out:
        fcntl.flock(out, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # A single append is normally atomic. Refuse a partial final JSONL line so a resume
        # cannot concatenate it with a new record.
        if journal.stat().st_size:
            with journal.open("rb") as check:
                check.seek(-1, 2)
                if check.read(1) != b"\n":
                    raise ValueError(f"Incomplete final line in {journal}; preserve it before resuming")
        done = {p for p, r in records(journal).items() if "error" not in r}
        todo = [p for p in manifest if p not in done]
        # Finish unprocessed episodes first when resuming from the original checkpoints.
        todo.sort(key=lambda p: (p in prior, int(p.rsplit('_', 1)[1].split('.')[0]) % 10000, p))
        if args.limit is not None:
            todo = todo[:args.limit]
        print(f"{kind}: retained {len(done)} enriched results and {len(prior)} original checkpoints; scheduled {len(todo)}", flush=True)
        if args.annotation_git_dir:
            for completed, row in enumerate(local_annotation_records(args.annotation_git_dir, todo, prior), 1):
                out.write(json.dumps(row, separators=(",", ":")) + "\n")
                if completed % 1000 == 0 or completed == len(todo):
                    print(f"annotations: pinned local Git blobs {completed}/{len(todo)}", flush=True)
            return 0
        t0 = time.monotonic()
        next_submit = time.monotonic()
        outstanding_errors = []
        with executor(max_workers=args.workers, **options) as pool:
            for retry_pass in range(args.retry_passes):
                paths = iter(todo)
                pending = set()
                outstanding_errors = []

                def submit():
                    nonlocal next_submit
                    path = next(paths, None)
                    if path is not None:
                        time.sleep(max(0, next_submit - time.monotonic()))
                        pending.add(pool.submit(run_job, fn, (path, prior.get(path))))
                        next_submit = time.monotonic() + 1 / args.requests_per_second

                for _ in range(min(len(todo), args.workers)):
                    submit()
                completed = 0
                while pending:
                    finished, pending = futures.wait(pending, return_when=futures.FIRST_COMPLETED)
                    for task in finished:
                        row = task.result()
                        out.write(json.dumps(row, separators=(",", ":")) + "\n")
                        completed += 1
                        if "error" in row:
                            outstanding_errors.append(row["path"])
                        if "retry_after" in row:
                            next_submit = max(next_submit, time.monotonic() + row["retry_after"] + 1)
                            if completed == 1 or sum("retry_after" in item.result() for item in finished) == 1:
                                print(f"{kind}: HTTP 429; waiting for resolver reset", flush=True)
                    for _ in finished:
                        submit()
                    if completed % 100 < len(finished) or completed == len(todo):
                        print(f"{kind}: pass {retry_pass + 1}: {completed}/{len(todo)}, "
                              f"{len(outstanding_errors)} errors, {time.monotonic()-t0:.1f}s", flush=True)
                if not outstanding_errors:
                    break
                todo = outstanding_errors
    return bool(outstanding_errors)


if __name__ == "__main__":
    raise SystemExit(main())
