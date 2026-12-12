"""Per-door joint-limit evidence, +/-20% limit sensitivity, and transition counts at full raw-row resolution.
Reuses data/dataset/labels_*.npz (no re-extraction). Writes only to OUT_DIR.

Per episode x door (and cabinet = any door):
  * recorded asset hash (expected_file_hash) and recorder version
  * max / min joint position; rows pinned at the 3.9.0 upper limit (|q - upper| < 1e-4) => direct evidence of the
    recorded upper limit; rows below the lower limit
  * open-label rows and transitions for upper-limit scale s in {0.8, 1.0, 1.2}; rows that change vs s=1;
    event-time shifts between s
  * events debounced at MIN_HOLD rows (0.5 s): flicker events shorter than that are counted separately
  * sampled-frame (10 Hz) label counts under both frame->state mappings (f-1 proprio, f-2 image)

Usage: audit_limits_transitions.py DATASET_DIR RAW_DIR LIMITS_JSON OUT_DIR
"""
import json
import os
import sys

import h5py
import numpy as np
import pandas as pd

TARGET = "top_cabinet_tynnnw_1"
F = 0.05
SCALES = (0.8, 1.0, 1.2)
MIN_HOLD = 15  # rows (0.5 s at 30 Hz)


def events(lab):
    """Return list of (row, to_state, hold_rows) for every label change."""
    ch = np.nonzero(np.diff(lab.astype(np.int8)))[0] + 1
    bounds = list(ch) + [len(lab)]
    return [(int(r), bool(lab[r]), int(bounds[i + 1] - r)) for i, r in enumerate(ch)]


def main(ds, raw_dir, limits_path, out):
    os.makedirs(out, exist_ok=True)
    lim = json.load(open(limits_path))["tynnnw"]["joints"]
    lo = np.array([j["lower_rad"] for j in lim])
    hi = np.array([j["upper_rad"] for j in lim])
    idx = pd.read_parquet(f"{ds}/index_qc.parquet")
    rows, evrows = [], []
    for ep, d in idx.groupby("episode_index"):
        rid = int(d.raw_episode_id.iloc[0])
        h = h5py.File(f"{raw_dir}/episode_{rid:08d}.hdf5", "r")
        sc = json.loads(h["data"].attrs["scene_file"])
        ahash = sc["objects_info"]["init_info"][TARGET]["args"].get("expected_file_hash")
        ver = sc["versions"]["omnigibson"]["version"]
        L = np.load(f"{ds}/labels_{rid:08d}.npz")
        q = L[f"joint_pos/{TARGET}"].astype(np.float64)
        T = len(q)
        f = d.frame_index.values
        labs = {s: q > lo + F * (s * hi - lo) for s in SCALES}  # (T, 2) per door
        base = labs[1.0]
        assert np.array_equal(base.any(1), L[f"open/{TARGET}"]), "rule mismatch with extracted labels"
        for di, door in enumerate(["left", "right", "cabinet_any"]):
            sel = (lambda a: a.any(1)) if di == 2 else (lambda a, di=di: a[:, di])
            qd = q.max(1) if di == 2 else q[:, di]
            hid = hi.max() if di == 2 else hi[di]
            ev = {s: events(sel(labs[s])) for s in SCALES}
            e1 = ev[1.0]
            rec = {
                "episode_index": ep, "raw_episode_id": rid, "recorder_version": ver, "asset_md5": ahash, "door": door,
                "split_v1": d.split.iloc[0], "raw_rows": T,
                "max_q_rad": round(float(qd.max()), 5), "min_q_rad": float(qd.min()),
                "rows_pinned_at_upper_1e-4": int((np.abs(qd - hid) < 1e-4).sum()),
                "rows_below_lower_-1e-3": int((qd < -1e-3).sum()),
                "open_rows": int(sel(base).sum()), "closed_rows": int((~sel(base)).sum()),
                "n_transitions": len(e1), "n_open_events": sum(1 for e in e1 if e[1]),
                "n_close_events": sum(1 for e in e1 if not e[1]),
                "n_flicker_events_hold_lt_0.5s": sum(1 for e in e1 if e[2] < MIN_HOLD),
                "event_rows": json.dumps([[e[0], "open" if e[1] else "close", e[2]] for e in e1]),
            }
            for s in (0.8, 1.2):
                rec[f"rows_changed_at_{s}x"] = int((sel(labs[s]) != sel(base)).sum())
                rec[f"n_transitions_at_{s}x"] = len(ev[s])
                if len(ev[s]) == len(e1):
                    rec[f"max_event_shift_rows_at_{s}x"] = int(max([abs(a[0] - b[0]) for a, b in zip(ev[s], e1)], default=0))
                else:
                    rec[f"max_event_shift_rows_at_{s}x"] = None
            for name, off in (("f-1", -1), ("f-2", -2)):
                r = np.clip(f + off, 0, T - 1)
                rec[f"sampled_open_{name}"] = int(sel(base)[r].sum())
                rec[f"sampled_closed_{name}"] = int((~sel(base)[r]).sum())
            rec["sampled_rows_differ_f1_vs_f2"] = int((sel(base)[np.clip(f - 1, 0, T - 1)]
                                                       != sel(base)[np.clip(f - 2, 0, T - 1)]).sum())
            rows.append(rec)
            for e in e1:
                evrows.append({"episode_index": ep, "door": door, "raw_row": e[0], "to": "open" if e[1] else "close",
                               "hold_rows": e[2], "flicker": e[2] < MIN_HOLD})
    df = pd.DataFrame(rows)
    df.to_csv(f"{out}/limits_transitions_per_episode_door.csv", index=False)
    pd.DataFrame(evrows).to_csv(f"{out}/door_events.csv", index=False)
    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    cols = ["episode_index", "door", "asset_md5", "max_q_rad", "rows_pinned_at_upper_1e-4", "open_rows", "closed_rows",
            "n_transitions", "n_open_events", "n_close_events", "n_flicker_events_hold_lt_0.5s",
            "rows_changed_at_0.8x", "rows_changed_at_1.2x", "n_transitions_at_0.8x", "n_transitions_at_1.2x",
            "max_event_shift_rows_at_0.8x", "max_event_shift_rows_at_1.2x", "sampled_rows_differ_f1_vs_f2"]
    print(df[cols].assign(asset_md5=df.asset_md5.str[:6]).to_string(index=False))
    tot = df.groupby("door")[["raw_rows", "open_rows", "rows_changed_at_0.8x", "rows_changed_at_1.2x", "n_transitions",
                              "n_flicker_events_hold_lt_0.5s", "n_transitions_at_0.8x", "n_transitions_at_1.2x",
                              "sampled_rows_differ_f1_vs_f2"]].sum()
    print(tot.to_string())
    json.dump(tot.reset_index().to_dict(orient="records"), open(f"{out}/limits_transitions_totals.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:5])
