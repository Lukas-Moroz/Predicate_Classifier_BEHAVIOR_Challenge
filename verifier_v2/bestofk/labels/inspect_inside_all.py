"""Which development tasks with `inside` goals can the existing offline INSIDE builder label?

For every task in coverage/goal_atoms.json with an `inside` goal atom (excluding reserved tasks and tasks already
labelled), read the first recorded episode (coverage/raw_scan), ground each goal atom's objects (wildcards expand over
the task scope) and ask data_relational/build_inside.geometry() for a checksum-matched asset of every subject and
container. Read-only; writes one JSON report.
usage: python inspect_inside_all.py <out.json>
"""
import glob
import json
import sys
import traceback
from fnmatch import fnmatch
from pathlib import Path

import h5py

V = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2")
sys.path.insert(0, str(V / "data_relational"))
sys.path.insert(0, str(V / "data/scripts"))
from build_inside import geometry  # noqa: E402

RESERVED = {11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96}
ALREADY = {50, 54, 62, 67, 70, 80, 91}


def main(out):
    atoms = json.loads((V / "coverage/goal_atoms.json").read_text())
    report = {}
    for key, entry in sorted(atoms.items(), key=lambda kv: int(kv[0])):
        task = int(key)
        inside = [a for a in entry["atoms"] if a[0] == "inside"]
        if not inside or task in RESERVED or task in ALREADY:
            continue
        rec = {"task_name": entry["task_id"], "atoms": inside}
        report[task] = rec
        raws = sorted(glob.glob(str(V / f"coverage/raw_scan/rawdata/task-{task:04d}/episode_*.hdf5")))
        if not raws:
            rec["status"] = "no_raw_scan_episode"
            continue
        try:
            with h5py.File(raws[0]) as h:
                scene = json.loads(h["data"].attrs["scene_file"])
            rec["raw"] = raws[0]
            rec["versions"] = scene.get("versions")
            scope = scene["metadata"]["task"]["inst_to_name"]
            specs = scene["objects_info"]["init_info"]
            pairs, objs = [], {}
            for _, pol, a, b in inside:
                A = [s for s in scope if fnmatch(s, a)]
                B = [s for s in scope if fnmatch(s, b)]
                for x in A:
                    for y in B:
                        pairs.append([x, y, pol])
                        objs.setdefault(x, False)
                        objs[y] = True
            rec["pairs"] = pairs
            rec["assets"] = {}
            for syn, is_container in objs.items():
                name = scope.get(syn)
                if name is None or name not in specs:
                    rec["assets"][syn] = {"geometry": "not_in_scene"}
                    continue
                args = specs[name]["args"]
                info = {"name": name, "model": args.get("model"), "category": args.get("category"),
                        "container": is_container}
                try:
                    geometry(args["category"], args["model"], args["expected_file_hash"], is_container)
                    info["geometry"] = "supported"
                except Exception as e:  # noqa: BLE001
                    info["geometry"] = f"{type(e).__name__}: {str(e)[:200]}"
                rec["assets"][syn] = info
            ok = [s for s, i in rec["assets"].items() if i.get("geometry") == "supported"]
            good_pairs = [p for p in pairs if p[0] in ok and p[1] in ok]
            rec["supported_pairs"] = len(good_pairs)
            rec["status"] = ("all_supported" if len(good_pairs) == len(pairs)
                             else "partial" if good_pairs else "none_supported")
        except Exception as e:  # noqa: BLE001
            rec["status"] = f"error: {type(e).__name__}: {e}"
            rec["trace"] = traceback.format_exc()[-1500:]
        print(task, entry["task_id"], rec["status"], rec.get("supported_pairs"), len(rec.get("pairs", [])), flush=True)
    Path(out).write_text(json.dumps(report, indent=1, default=str))
    counts = {}
    for r in report.values():
        counts[r["status"].split(":")[0]] = counts.get(r["status"].split(":")[0], 0) + 1
    print("SUMMARY", counts, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
