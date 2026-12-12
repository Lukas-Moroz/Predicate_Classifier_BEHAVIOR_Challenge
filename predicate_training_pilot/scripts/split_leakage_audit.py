"""Compare candidate episode splits and check for leakage. Read-only on all inputs; writes only to OUT_DIR.

Splits: v1 = data/splits.json (this pilot); codex = training/runs/slurm-*/results/split_manifest.json.
Per split: episodes, recorder versions, cabinet asset hashes, task instances, per-door and cabinet class counts at
both frame mappings, debounced door events, DOOR_SKILL phase-matched support.
Leakage: episode / task-instance overlap; near-duplicate images across splits (16x16 grayscale, mean abs diff in
0-255 units), compared with the same statistic within an episode at >= 10 s separation.

Usage: split_leakage_audit.py DATASET_DIR SPLITS_V1 CODEX_SPLIT_MANIFEST LIMITS_CSV EVENTS_CSV OUT_DIR
"""
import json
import os
import sys

import cv2
import numpy as np
import pandas as pd

DUP_THRESH = 3.0  # mean abs diff (0-255) on 16x16 grayscale: visually near-identical


def thumbs(ds, rid):
    fr = np.load(f"{ds}/frames_{rid:08d}.npy", mmap_mode="r")
    return np.stack([cv2.resize(cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_RGB2GRAY), (16, 16),
                                interpolation=cv2.INTER_AREA) for x in fr]).reshape(len(fr), -1).astype(np.float32)


def nn_l1(a, b, chunk=512):
    out = np.empty(len(a), np.float32)
    for i in range(0, len(a), chunk):
        out[i:i + chunk] = np.abs(a[i:i + chunk, None, :] - b[None, :, :]).mean(-1).min(1)
    return out


def main(ds, splits_v1, codex_manifest, limits_csv, events_csv, out):
    os.makedirs(out, exist_ok=True)
    idx = pd.read_parquet(f"{ds}/index_qc.parquet")
    lim = pd.read_csv(limits_csv)
    ev = pd.read_csv(events_csv)
    v1 = json.load(open(splits_v1))
    cx = json.load(open(codex_manifest))["splits"]
    splits = {"v1": {s: v1[s] for s in ("train", "val", "test")},
              "codex": {"train": [e["episode_index"] for e in cx["train"]["episodes"]],
                        "val": [e["episode_index"] for e in cx["validation"]["episodes"]],
                        "test": [e["episode_index"] for e in cx["test"]["episodes"]]}}
    meta = lim[lim.door == "cabinet_any"].set_index("episode_index")
    door_skill = idx.skill.str.contains("open door|close door") & ~idx.flag_not_in_view & ~idx.flag_any
    report = {}
    for name, sp in splits.items():
        eps_all = sum(sp.values(), [])
        assert len(eps_all) == len(set(eps_all)) == 10, f"{name}: overlap or missing episodes"
        r = {}
        for s, eps in sp.items():
            d = idx[idx.episode_index.isin(eps)]
            L = lim[lim.episode_index.isin(eps)]
            e = ev[ev.episode_index.isin(eps) & ~ev.flicker]
            r[s] = {
                "episodes": sorted(eps),
                "task_instances": sorted(d.task_instance_id.unique().tolist()),
                "recorder_versions": meta.loc[eps].recorder_version.value_counts().to_dict(),
                "asset_md5": {k[:6]: v for k, v in meta.loc[eps].asset_md5.value_counts().items()},
                "frames": int(len(d)),
                "cabinet_open_closed_f-2": [int(d.open_target.sum()), int((~d.open_target).sum())],
                "left_open_closed_f-2": [int(L[L.door == "left"]["sampled_open_f-2"].sum()), int(L[L.door == "left"]["sampled_closed_f-2"].sum())],
                "right_open_closed_f-2": [int(L[L.door == "right"]["sampled_open_f-2"].sum()), int(L[L.door == "right"]["sampled_closed_f-2"].sum())],
                "debounced_events_cabinet": int((e.door == "cabinet_any").sum()),
                "debounced_events_per_door": int(e.door.isin(["left", "right"]).sum()),
                "door_skill_open_closed": [int((door_skill & d.open_target.reindex(idx.index, fill_value=False)).loc[d.index].sum()),
                                           int((door_skill & ~idx.open_target).loc[d.index].sum())],
            }
        report[name] = r
    # near-duplicate leakage, computed once per episode pair class
    th = {rid: thumbs(ds, rid) for rid in idx.raw_episode_id.unique()}
    ep2rid = idx.groupby("episode_index").raw_episode_id.first().to_dict()
    within = []
    for ep, rid in ep2rid.items():
        t = th[rid]
        a, b = t[::20], t  # subsample queries
        fa = np.arange(0, len(t), 20)
        dmat = np.abs(a[:, None, :] - b[None, :, :]).mean(-1)
        far = np.abs(fa[:, None] - np.arange(len(t))[None, :]) >= 100  # >= 10 s apart (10 Hz)
        dmat[~far] = np.inf
        within.append(dmat.min(1))
    within = np.concatenate(within)
    leak = {"within_episode_nn_ge10s": {"median": float(np.median(within)), "p05": float(np.quantile(within, 0.05)),
                                        "frac_below_thresh": float((within < DUP_THRESH).mean())}}
    for name, sp in splits.items():
        train = np.concatenate([th[ep2rid[e]] for e in sp["train"]])
        res = {}
        for s in ("val", "test"):
            q = np.concatenate([th[ep2rid[e]][::5] for e in sp[s]])
            nn = nn_l1(q, train)
            res[s] = {"queries": int(len(q)), "nn_median": float(np.median(nn)), "nn_p05": float(np.quantile(nn, 0.05)),
                      "frac_near_duplicate": float((nn < DUP_THRESH).mean())}
        leak[name] = res
    report["leakage"] = leak
    report["dup_thresh_mean_abs_diff_16px"] = DUP_THRESH
    json.dump(report, open(f"{out}/split_leakage_audit.json", "w"), indent=1, default=str)
    for name in splits:
        print("==", name)
        for s, v in report[name].items():
            print(" ", s, json.dumps(v, default=str))
    print(json.dumps(leak, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:7])
