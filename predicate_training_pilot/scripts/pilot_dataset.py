"""Training-ready view of the OPEN pilot dataset (head RGB, 128x128, 10 Hz).

Label: `open_target` = OmniGibson Open(top_cabinet_tynnnw_1) at raw row f-2 (image->state mapping, see README).
All frames are kept. Flag columns (flag_transition_window, flag_near_threshold, flag_offset_disagree,
label_limit_sensitive, flag_not_in_view) are carried so evaluation can be sliced; nothing is silently removed.
"""
import json
import os

import numpy as np
import pandas as pd


class OpenPilotFrames:
    def __init__(self, dataset_dir, split, manifest="manifest.json"):
        self.dir = dataset_dir
        self.man = json.load(open(os.path.join(dataset_dir, manifest)))
        idx = pd.read_parquet(os.path.join(dataset_dir, "index_qc.parquet"))
        self.index = idx[idx.split == split].reset_index(drop=True)
        self.frames = {rid: np.load(os.path.join(dataset_dir, f"frames_{rid:08d}.npy"), mmap_mode="r")
                       for rid in self.index.raw_episode_id.unique()}
        self.mean = np.array(self.man["train_rgb_mean"], np.float32)
        self.std = np.array(self.man["train_rgb_std"], np.float32)

    def __len__(self):
        return len(self.index)

    def __getitem__(self, i):
        r = self.index.iloc[i]
        img = (self.frames[r.raw_episode_id][r.img_idx].astype(np.float32) / 255.0 - self.mean) / self.std
        return img.transpose(2, 0, 1), np.float32(r.open_target), i
