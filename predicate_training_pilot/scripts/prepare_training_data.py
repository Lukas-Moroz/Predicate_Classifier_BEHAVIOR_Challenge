"""Finalize the OPEN pilot dataset for a lightweight image classifier: integrity checks, train-only normalization
stats, majority-class reference numbers, manifest, and a labelled contact sheet for visual sanity checking.

Usage: prepare_training_data.py DATASET_DIR SPLITS_JSON EVIDENCE_DIR
"""
import hashlib
import json
import sys

import cv2
import numpy as np
import pandas as pd


def main(ds, splits_path, ev):
    idx = pd.read_parquet(f"{ds}/index_qc.parquet")
    splits = json.load(open(splits_path))
    # integrity: episode-disjoint splits, image count matches index, label dtype
    sets = {s: set(splits[s]) for s in ("train", "val", "test")}
    assert not (sets["train"] & sets["val"] or sets["train"] & sets["test"] or sets["val"] & sets["test"])
    assert set(idx.episode_index) == sets["train"] | sets["val"] | sets["test"]
    files = {}
    s1 = np.zeros(3)
    s2 = np.zeros(3)
    n = 0
    for rid, d in idx.groupby("raw_episode_id"):
        fr = np.load(f"{ds}/frames_{rid:08d}.npy", mmap_mode="r")
        assert fr.shape[0] == len(d) and fr.shape[1:] == (128, 128, 3) and fr.dtype == np.uint8
        assert (d.img_idx.values == np.arange(len(d))).all()
        files[f"frames_{rid:08d}.npy"] = hashlib.sha256(open(f"{ds}/frames_{rid:08d}.npy", "rb").read()).hexdigest()
        if d.split.iloc[0] == "train":
            x = fr.reshape(-1, 3).astype(np.float64) / 255.0
            s1 += x.sum(0)
            s2 += (x ** 2).sum(0)
            n += len(x)
    mean = s1 / n
    std = np.sqrt(s2 / n - mean ** 2)
    ref = {}
    maj = bool(idx[idx.split == "train"].open_target.mean() >= 0.5)
    for s in ("train", "val", "test"):
        y = idx[idx.split == s].open_target.values
        ref[s] = {"n": int(len(y)), "pos_rate": round(float(y.mean()), 4),
                  "majority_class_accuracy": round(float((y == maj).mean()), 4),
                  "majority_class_balanced_accuracy": 0.5}
    door = idx.skill.str.contains("open door|close door") & ~idx.flag_not_in_view & ~idx.flag_any
    door_slice = {s: {"closed": int((door & (idx.split == s) & ~idx.open_target).sum()),
                      "open": int((door & (idx.split == s) & idx.open_target).sum())} for s in ("train", "val", "test")}
    man = {
        "task": "rearranging_kitchen_furniture (task-0008)", "camera": "observation.rgb.zed_link_camera_0 (head)",
        "image": [128, 128, 3], "sample_rate_hz": 10, "label": "open_target",
        "label_definition": "OmniGibson 3.9.2 Open rule on serialized joint state of top_cabinet_tynnnw_1 "
                            "(f=0.05 of 0-110 deg revolute range, any door), raw row f-2",
        "secondary_label": "open_target_proprio_map (raw row f-1)",
        "splits": {s: splits[s] for s in ("train", "val", "test")}, "majority_class_in_train": "open" if maj else "closed",
        "reference_baselines": ref, "train_rgb_mean": mean.round(5).tolist(), "train_rgb_std": std.round(5).tolist(),
        "flag_columns": ["flag_transition_window", "flag_near_threshold", "flag_offset_disagree",
                         "label_limit_sensitive", "flag_not_in_view", "flag_any"],
        "recommended_eval_slices": ["all", "flag_any == False", "flag_not_in_view == False",
                                    "flag_any == False & flag_not_in_view == False",
                                    "DOOR_SKILL: skill contains 'open door'|'close door' & in view & flag_any == False"],
        "phase_confound_note": "label is closed only before the first opening and after the final closing, so OPEN "
                               "correlates with task phase/location; mid-episode frames are always open. DOOR_SKILL "
                               "is the phase-matched slice (same place, both labels) and is the primary test of "
                               "whether a model reads door state rather than task phase. See evidence/confound_check.txt",
        "door_skill_slice_counts": door_slice,
        "recommended_metrics": ["accuracy", "balanced accuracy", "precision/recall/F1 for both classes", "confusion matrix"],
        "frame_files_sha256": files,
    }
    json.dump(man, open(f"{ds}/manifest.json", "w"), indent=1)
    # contact sheet: per split, 4 open + 4 closed random frames, plus flagged examples
    rng = np.random.default_rng(0)
    rows = []
    for s in ("train", "val", "test"):
        for lab in (True, False):
            sub = idx[(idx.split == s) & (idx.open_target == lab) & ~idx.flag_any]
            pick = sub.iloc[rng.choice(len(sub), 6, replace=False)]
            tiles = []
            for _, r in pick.iterrows():
                im = np.load(f"{ds}/frames_{r.raw_episode_id:08d}.npy", mmap_mode="r")[r.img_idx].copy()
                im = cv2.resize(im, (192, 192), interpolation=cv2.INTER_NEAREST)
                cv2.putText(im, f"{s} {'OPEN' if lab else 'closed'} {r.episode_index}:{r.frame_index}",
                            (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 0), 1)
                cv2.putText(im, f"vis={int(not r.flag_not_in_view)} fr={max(r.open_frac_left, r.open_frac_right):.2f}",
                            (3, 186), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 0), 1)
                tiles.append(im)
            rows.append(np.concatenate(tiles, 1))
    cv2.imwrite(f"{ev}/contact_sheet_open_closed.jpg", cv2.cvtColor(np.concatenate(rows, 0), cv2.COLOR_RGB2BGR))
    print(json.dumps({k: man[k] for k in ("splits", "reference_baselines", "train_rgb_mean", "train_rgb_std")}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
