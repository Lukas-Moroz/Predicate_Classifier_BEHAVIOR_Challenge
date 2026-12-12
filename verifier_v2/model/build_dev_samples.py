"""Convert Codex's pilot crop table (task 0008, read-only) into the shared verifier_v2 samples schema.

Source: ../../predicate_training_pilot/experiments/siglip_open_v1/dataset/frames.parquet (+ manifest.json).
Output: dev_samples.parquet (DEV / FALLBACK dataset: one task, one scene, one cabinet; no held-out task).

Column mapping (pilot -> shared):
  episode_index -> episode_id; video_frame (global decode index into the chunk mp4) -> frame;
  frame_index (episode-local, 30 Hz) -> frame_in_episode (extra) and t_seconds = frame_index / 30;
  x0,y0,x1,y1 -> crop_*; crop_source = sim_projected (has_crop) else full_frame;
  open_target -> label, set to -1 (unknown) when flag_any (pilot QC: transition window / near threshold /
  frame-offset disagreement) or flag_not_in_view (object outside the camera frustum, image cannot show it);
  skill -> phase_name; split: train->train, val->val, test->test_episode.
Pilot's label semantics: Open(top_cabinet_tynnnw_1), OmniGibson 3.9.2 rule, RGB frame f uses sim row max(f-2,0).
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common import MODEL_DIR, read_json, sha256_file, write_json

PC = MODEL_DIR.parents[1]  # predicate_classifier/
PILOT_EXP = PC / "predicate_training_pilot/experiments/siglip_open_v1"
VIDEO = PC / "predicate_training_pilot/data/demos/videos/observation.rgb.zed_link_camera_0/chunk-008/file-000.mp4"
W = 720
TARGET = "top_cabinet_tynnnw_1"
FLAG_COLS = ["flag_transition_window", "flag_near_threshold", "flag_offset_disagree", "flag_not_in_view",
             "label_limit_sensitive"]


def main(out):
    frames = PILOT_EXP / "dataset/frames.parquet"
    manifest = read_json(PILOT_EXP / "dataset/manifest.json")
    if sha256_file(frames) != manifest["frame_table_sha256"]:
        raise ValueError("pilot frames.parquet does not match its manifest")
    vkey = "data/demos/videos/observation.rgb.zed_link_camera_0/chunk-008/file-000.mp4"
    if sha256_file(VIDEO) != manifest["input_sha256"][vkey]:
        raise ValueError("pilot video changed since crop validation")
    d = pd.read_parquet(frames)
    assert d.video_frame.is_unique

    flags = d[FLAG_COLS].apply(lambda r: ",".join(c.removeprefix("flag_") for c in FLAG_COLS if r[c]), axis=1)
    uncertain = d.flag_any | d.flag_not_in_view
    label = np.where(uncertain, -1, d.open_target.astype(int))
    has_crop = d.has_crop.to_numpy()
    crop = np.where(has_crop[:, None], d[["x0", "y0", "x1", "y1"]].to_numpy(), np.array([[0, 0, W, W]]))
    split = d.split.map({"train": "train", "val": "val", "test": "test_episode"})
    assert split.notna().all()
    out_df = pd.DataFrame({
        "sample_id": [f"t0008_ep{e}_f{f:05d}_head_open_{TARGET}" for e, f in zip(d.episode_index, d.frame_index)],
        "task_id": 8, "task_name": "rearranging_kitchen_furniture", "scene": "house_double_floor_lower",
        "episode_id": d.episode_index.astype(np.int64), "frame": d.video_frame.astype(np.int64), "camera": "head",
        "video_path": str(VIDEO),
        "crop_x0": crop[:, 0].astype(np.int64), "crop_y0": crop[:, 1].astype(np.int64),
        "crop_x1": crop[:, 2].astype(np.int64), "crop_y1": crop[:, 3].astype(np.int64),
        "crop_source": np.where(has_crop, "sim_projected", "full_frame"),
        "predicate": "open", "args": TARGET, "object_category": "cabinet",
        "query_text": "the cabinet is open", "label": label.astype(np.int64), "flags": flags,
        "t_seconds": (d.frame_index / 30.0).astype(float), "phase_name": d.skill.fillna("").astype(str),
        "split": split,
        # extras (not in the shared schema; kept for traceability)
        "frame_in_episode": d.frame_index.astype(np.int64), "raw_episode_id": d.raw_episode_id.astype(np.int64),
        "source_label_open_target": d.open_target.astype(bool),
    })
    out_df.to_parquet(out, index=False)
    summary = {
        "source_frames_parquet": str(frames), "source_frames_sha256": manifest["frame_table_sha256"],
        "source_manifest_sha256": sha256_file(PILOT_EXP / "dataset/manifest.json"),
        "video": str(VIDEO), "video_sha256": manifest["input_sha256"][vkey],
        "output": str(out), "output_sha256": sha256_file(out), "rows": len(out_df),
        "counts": {s: {str(k): int(v) for k, v in g.label.value_counts().sort_index().items()}
                   for s, g in out_df.groupby("split")},
        "note": "DEV/FALLBACK: single task (0008), single scene, single object; no test_heldout_task split. "
                "frame = global decode index into the chunk mp4 (pilot video_frame).",
    }
    write_json(Path(out).with_suffix(".manifest.json"), summary)
    print(summary)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=MODEL_DIR / "dev_samples.parquet")
    main(ap.parse_args().out)
