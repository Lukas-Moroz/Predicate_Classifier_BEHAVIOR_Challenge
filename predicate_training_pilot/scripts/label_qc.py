"""Label QC, uncertainty flags, and episode-level splits for the OPEN pilot. Writes NEW files only:
  data/dataset/index_qc.parquet, evidence/label_qc_per_episode.csv, evidence/label_qc_summary.json, data/splits.json

Image->state mapping: published head-RGB frame f shows raw row f-2 (evidence/alignment_visual_*.jsonl, 10/10 episodes);
proprio at frame f matches row f-1 (evidence/alignment_proprio.jsonl). Training label = OPEN at row f-2;
the f-1 label is kept as `open_target_proprio_map`. Nothing is dropped; uncertain frames are flagged.

Usage: label_qc.py DATASET_DIR LIMITS_JSON EVIDENCE_DIR SPLITS_OUT
"""
import json
import sys

import numpy as np
import pandas as pd

TARGET, OTHER = "top_cabinet_tynnnw_1", "top_cabinet_tynnnw_0"
OFFSET_VISUAL, OFFSET_PROPRIO = -2, -1
TRANSITION_WINDOW = 3  # frames; covers the f-1 vs f-2 disagreement plus one frame of margin
NEAR_THRESHOLD = 0.02  # |openness fraction - 0.05| below this -> door within ~2.2 deg of the decision boundary
SPLITS = {"train": [1600, 1601, 1603, 1605, 1606, 1609], "val": [1604], "test": [1602, 1607, 1608]}


def main(ds, limits_path, ev, splits_out):
    idx = pd.read_parquet(f"{ds}/index.parquet")
    hi = np.array([j["upper_rad"] for j in json.load(open(limits_path))["tynnnw"]["joints"]])
    out, per_ep = [], []
    for ep, d in idx.groupby("episode_index", sort=True):
        rid = int(d.raw_episode_id.iloc[0])
        L = np.load(f"{ds}/labels_{rid:08d}.npz")
        T = int(L["T"])
        open_raw = L[f"open/{TARGET}"]
        q = L[f"joint_pos/{TARGET}"]
        frac = L[f"open_frac/{TARGET}"]
        f = d.frame_index.values
        rv = np.clip(f + OFFSET_VISUAL, 0, T - 1)
        rp = np.clip(f + OFFSET_PROPRIO, 0, T - 1)
        flips = np.nonzero(np.diff(open_raw.astype(int)))[0] + 1  # raw rows where label changes
        flip_frames = flips - OFFSET_VISUAL  # published frame showing that row
        dist = np.min(np.abs(f[:, None] - flip_frames[None, :]), axis=1) if len(flips) else np.full(len(f), 10**6)
        d = d.copy()
        d["raw_row_visual"] = rv
        d["open_target"] = open_raw[rv]
        d["open_target_proprio_map"] = open_raw[rp]
        d["open_other"] = L[f"open/{OTHER}"][rv]
        d["open_frac_left"], d["open_frac_right"] = frac[rv, 0], frac[rv, 1]
        d["frames_to_nearest_flip"] = dist
        d["flag_transition_window"] = dist <= TRANSITION_WINDOW
        d["flag_near_threshold"] = np.abs(frac[rv].max(1) - 0.05) < NEAR_THRESHOLD  # decisive (most-open) door
        d["flag_offset_disagree"] = d.open_target.values != d.open_target_proprio_map.values
        d["flag_not_in_view"] = ~d.vis_center_in_image.values & (d.vis_bbox_frac_in_image.values < 0.25)
        d["flag_any"] = d[["flag_transition_window", "flag_near_threshold", "flag_offset_disagree",
                           "label_limit_sensitive"]].any(axis=1)
        d["split"] = next(k for k, v in SPLITS.items() if ep in v)
        out.append(d)
        events = [{"raw_row": int(r), "published_frame_visual": int(r - OFFSET_VISUAL),
                   "to": "open" if open_raw[r] else "closed"} for r in flips]
        ann = d.groupby("skill").frame_index.agg(["min", "max"])
        per_ep.append({
            "episode_index": ep, "raw_episode_id": rid, "split": d.split.iloc[0],
            "frames_sampled": len(d), "open": int(d.open_target.sum()), "closed": int((~d.open_target).sum()),
            "open_frac": round(float(d.open_target.mean()), 4),
            "n_transitions": len(flips), "transitions": json.dumps(events),
            "other_cabinet_ever_open": bool(L[f"open/{OTHER}"].any()),
            "max_q_left_rad": round(float(np.nanmax(q[:, 0])), 4), "max_q_right_rad": round(float(np.nanmax(q[:, 1])), 4),
            "limit_rad": round(float(hi.max()), 4),
            "max_q_over_limit": bool((np.nanmax(q, 0) > hi + 1e-3).any()),
            "final_state_open": bool(open_raw[-1]),
            "flag_transition_window": int(d.flag_transition_window.sum()),
            "flag_near_threshold": int(d.flag_near_threshold.sum()),
            "flag_offset_disagree": int(d.flag_offset_disagree.sum()),
            "flag_limit_sensitive": int(d.label_limit_sensitive.sum()),
            "flag_not_in_view": int(d.flag_not_in_view.sum()),
            "flag_any": int(d.flag_any.sum()),
            "open_door_annot_frames": json.dumps(ann.loc[[s for s in ann.index if "open door" in s]].values.tolist()),
            "close_door_annot_frames": json.dumps(ann.loc[[s for s in ann.index if "close door" in s]].values.tolist()),
        })
        # transitions inside the matching annotated skill window?
        ok = []
        for e in events:
            spans = json.loads(per_ep[-1]["open_door_annot_frames" if e["to"] == "open" else "close_door_annot_frames"])
            ok.append(any(a - 3 <= e["published_frame_visual"] <= b + 3 for a, b in spans))
        per_ep[-1]["transitions_inside_annotated_skill"] = json.dumps(ok)
    df = pd.concat(out, ignore_index=True)
    df.to_parquet(f"{ds}/index_qc.parquet")
    pe = pd.DataFrame(per_ep)
    pe.to_csv(f"{ev}/label_qc_per_episode.csv", index=False)
    summ = {"offset_visual": OFFSET_VISUAL, "offset_proprio": OFFSET_PROPRIO, "transition_window": TRANSITION_WINDOW,
            "by_split": {s: {"episodes": SPLITS[s], "frames": int((df.split == s).sum()),
                             "open": int(df[df.split == s].open_target.sum()),
                             "closed": int((~df[df.split == s].open_target).sum()),
                             "flag_any": int(df[df.split == s].flag_any.sum()),
                             "not_in_view": int(df[df.split == s].flag_not_in_view.sum())} for s in SPLITS}}
    json.dump(summ, open(f"{ev}/label_qc_summary.json", "w"), indent=1)
    json.dump({**SPLITS, "rule": "whole episodes; test mixes recorder versions 1.2.0-alpha (80080) and 3.7.0-alpha"},
              open(splits_out, "w"), indent=1)
    pd.set_option("display.width", 250)
    print(pe[["episode_index", "split", "frames_sampled", "open", "closed", "open_frac", "n_transitions",
              "transitions_inside_annotated_skill", "max_q_left_rad", "max_q_right_rad", "final_state_open",
              "flag_transition_window", "flag_near_threshold", "flag_offset_disagree", "flag_limit_sensitive",
              "flag_not_in_view", "flag_any"]].to_string(index=False))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
