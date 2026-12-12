"""Held-object (assisted-grasp) state per inside_v2_truth row, from the raw demo HDF5 on CPU. No simulator, no replay.

Source: OmniGibson Robot.serialize (OmniGibson/omnigibson/robots/robot.py:96-102, 1123-1169) appends, for each arm that holds
an object, a block [_AG_MAGIC=1e8+123456, arm_idx, obj_uuid, link_idx, ...17 floats]. Non-grasping arms are omitted. uuid =
float32(md5(name) % 1e8) (as data_open_v2/scripts/extract_states.py). R1Pro arm_names: 0=left, 1=right.
Row alignment: uses the sidecar's own raw_group/raw_row (already the frame->row f-2 alignment used for the labels).
Robot is serialized every row (extract_states.py asserts one robot hit per row); we record robot_in_row anyway.
Output: held_state.parquet keyed by sample_id (train_sets untouched). Usage: build_held.py OUT.parquet
"""
import hashlib, json, sys
from pathlib import Path
import h5py, numpy as np, pandas as pd

V = Path(__file__).resolve().parents[2]
TS = V / "train_sets/inside_v2_truth"
ROOTS = [V / "data_relational/raw/rawdata", V / "data/raw/rawdata", V / "data_open_v2/raw/rawdata"]
MAGIC = np.float32(1e8 + 123456)
ARMS = {0: "left", 1: "right"}


def uuid(n):
    return int(np.float32(int(hashlib.md5(n.encode()).hexdigest(), 16) % 10**8))


def raw_path(ep):
    name = f"task-{ep // 10000:04d}/episode_{ep:08d}.hdf5"
    for r in ROOTS:
        if (r / name).exists():
            return r / name
    raise FileNotFoundError(name)


def main(out):
    s = pd.read_parquet(TS / "samples.parquet")
    x = pd.read_parquet(TS / "samples_extra.parquet")[["sample_id", "raw_episode_id", "raw_group", "raw_row", "cavity_margin_m"]]
    m = s[["sample_id", "args", "label", "task_id", "split"]].merge(x, on="sample_id", validate="one_to_one")
    rows, report = [], {}
    for ep, g in m.groupby("raw_episode_id"):
        p = raw_path(int(ep)); h = h5py.File(p, "r")
        sc = json.loads(h["data"].attrs["scene_file"]); reg = sc["state"]["registry"]["object_registry"]
        u2n = {uuid(n): n for n in reg}
        robot = sc["metadata"]["task"]["inst_to_name"]["agent.n.01_1"]; ur = np.float32(uuid(robot))
        grp = g.raw_group.unique(); assert len(grp) == 1, (ep, grp)
        S = h[f"data/{grp[0]}/state"]; sz = h[f"data/{grp[0]}/state_size"][()]
        need = np.unique(g.raw_row.to_numpy())
        held = {}
        unresolved = 0
        for r in need:
            row = S[int(r)][: sz[int(r)]]
            d = {"left": "", "right": "", "robot_in_row": bool((row == ur).any())}
            for i in np.nonzero(row == MAGIC)[0]:
                arm = ARMS.get(int(row[i + 1]), f"arm{int(row[i + 1])}")
                n = u2n.get(int(row[i + 2]))
                if n is None:
                    unresolved += 1; n = f"?{int(row[i + 2])}"
                d[arm] = n
            held[int(r)] = d
        for t in g.itertuples():
            d = held[int(t.raw_row)]; a, b = t.args.split(",")[:2]
            hs = {d["left"], d["right"]} - {""}
            rows.append({"sample_id": t.sample_id, "raw_episode_id": int(ep), "raw_row": int(t.raw_row),
                         "held_left": d["left"], "held_right": d["right"], "item_held": a in hs, "container_held": b in hs,
                         "any_held": bool(hs), "robot_in_row": d["robot_in_row"]})
        report[int(ep)] = {"raw": str(p.relative_to(V)), "rows": len(need), "unresolved_uuid": unresolved,
                           "robot_missing_rows": int(sum(not v["robot_in_row"] for v in held.values())),
                           "any_held_frac": round(float(np.mean([bool({v["left"], v["right"]} - {""}) for v in held.values()])), 3)}
        print(ep, report[int(ep)], flush=True)
    o = pd.DataFrame(rows)
    assert len(o) == len(m) and o.sample_id.is_unique
    o.to_parquet(out, index=False)
    mm = m.merge(o, on="sample_id")
    near = mm[(mm.label == 0) & mm.item_held & mm.cavity_margin_m.between(-0.05, 0)]
    summ = {"rows": len(o), "item_held": int(o.item_held.sum()), "container_held": int(o.container_held.sum()),
            "item_held_and_label1": int((mm.item_held & (mm.label == 1)).sum()),
            "held_at_opening_candidates(label0,item_held,margin in[-5cm,0])": len(near),
            "candidates_by_task": near.groupby("task_id").size().to_dict(),
            "candidates_by_split": near.groupby("split").size().to_dict(), "episodes": report}
    Path(out).with_suffix(".json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps({k: v for k, v in summ.items() if k != "episodes"}, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
