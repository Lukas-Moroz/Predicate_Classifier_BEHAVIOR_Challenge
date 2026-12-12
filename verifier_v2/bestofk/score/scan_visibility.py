"""Per (episode, goal atom, logged head frame): is the atom geometrically visible (same rule as
rollout_eval/build_tables.py), and its simulator truth. Diagnostic for the estimated-q rule (how often the final
frames show the atom). Reads every finished best-of-K episode; writes one parquet.

usage: python scan_visibility.py --out <file.parquet> [--procs 16]
"""
import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_bok_tables as B  # noqa: E402  (patches build_tables / rolllib as for the tables)

BT, L = B.BT, B.L


def scan(ep):
    run, name, d, done = ep
    meta = json.loads((d / "meta.json").read_text())
    K = L.kmat(meta["cameras"]["head"])
    atoms = B.all_goal_atoms(meta)
    po = meta["pose_objects"]
    out = []
    steps = [r for r in L.read_steps(d / "steps.jsonl") if "head" in r.get("frames", {}) and "head" in r.get("cam", {})]
    n = len(steps)
    for i, r in enumerate(steps):
        view = r["cam"]["head"]["view"]
        for a in atoms:
            truth = r["pred"].get(a["key"])
            recs = [r.get("obj_pose", {}).get(o) for o in a["args"]]
            vis = False
            if all(x is not None for x in recs):
                if a["pred"] in ("toggled_on", "open"):
                    raw, depth = BT.single_box(recs[0], po[a["args"][0]], view, K)
                    if raw is not None:
                        inf, w, h, carea = L.box_stats(raw)
                        vis = bool(0.2 < depth < 8 and min(w, h) >= BT.MIN_SIDE_SINGLE
                                   and (inf >= BT.MIN_IN_FRAC or carea >= BT.MIN_CLIP_AREA))
                else:
                    (ra, da), (rb, db) = BT.aabb_box(recs[0], view, K), BT.aabb_box(recs[1], view, K)
                    if ra is not None and rb is not None:
                        ca_, cb_ = np.clip(ra, 0, L.W_HEAD), np.clip(rb, 0, L.W_HEAD)
                        sa, sb = ca_[2:] - ca_[:2], cb_[2:] - cb_[:2]
                        vis = bool(min(sa) >= 8 and min(sb) >= 20 and 0.2 < da < 8 and 0.2 < db < 8)
                    joints = r.get("joints", {}).get(a["args"][1])
                    if joints is not None and truth == 1 and not (np.abs(joints) > BT.CLOSED_Q).any():
                        vis = False
            out.append((run, name, meta["task"], a["key"], a["pred"], int(r["t"]), i, n, vis,
                        -1 if truth is None else int(truth)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--procs", type=int, default=16)
    a = ap.parse_args()
    eps = [e for e in L.find_episodes(L.RUNS, False) if e[0].startswith(B.TASKS)]
    with Pool(a.procs) as p:
        res = p.map(scan, eps, chunksize=1)
    df = pd.DataFrame([x for r in res for x in r], columns=["run", "episode", "task", "atom", "pred", "t", "frame_idx",
                                                            "n_frames", "visible", "truth"])
    df.to_parquet(a.out, index=False)
    print(len(df), "rows", df.groupby(["run", "episode"]).ngroups, "episodes")


if __name__ == "__main__":
    main()
