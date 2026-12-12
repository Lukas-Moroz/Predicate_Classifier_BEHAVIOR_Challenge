"""Contact sheet: per task (first episode with a toggle), crops at toggle-row offsets -30..+30 frames.
Each tile is the sample crop (as in samples.parquet) with its label; used for visual QC of ToggledOn labels
and the f-2 frame/state alignment. Usage: contact_sheet.py build_dir out.png"""
import sys
import cv2
import numpy as np
import pandas as pd
from crops import decode_frames

build, out = sys.argv[1], sys.argv[2]
s = pd.read_parquet(f"{build}/samples.parquet")
x = pd.read_parquet(f"{build}/samples_extra.parquet")
s = s.merge(x[["sample_id", "frame_in_episode", "raw_row", "rows_to_toggle"]], on="sample_id")
OFFS = [-30, -10, -4, -2, -1, 0, 1, 2, 4, 10, 30]  # in raw rows relative to the toggle row
T = 150
sheet_rows = []
for task, g in s.groupby("task_id"):
    ep = sorted(g.episode_id.unique())[0]
    e = g[g.episode_id == ep].sort_values("raw_row")
    tog = e[e.label.diff() == 1]
    if tog.empty:
        continue
    t_row = int(tog.raw_row.iloc[0])
    tiles = []
    for o in OFFS:
        r = e.iloc[(e.raw_row - (t_row + o)).abs().argsort().iloc[0]]
        tiles.append((r, o))
    video = tiles[0][0].video_path
    frames = {int(r.frame): None for r, _ in tiles}
    for f, img in decode_frames(video, frames):
        frames[f] = img
    row = []
    for r, o in tiles:
        img = frames[int(r.frame)][int(r.crop_y0):int(r.crop_y1), int(r.crop_x0):int(r.crop_x1)]
        img = cv2.resize(np.ascontiguousarray(img), (T, T))
        cv2.putText(img, f"d{o:+d} L{r.label}", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 0), 1)
        cv2.putText(img, f"raw{int(r.raw_row)}", (3, T - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
        row.append(img)
    cv2.putText(row[0], f"task{task} ep{ep}", (3, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    sheet_rows.append(np.concatenate(row, 1))
cv2.imwrite(out, cv2.cvtColor(np.concatenate(sheet_rows, 0), cv2.COLOR_RGB2BGR))
print("wrote", out)
