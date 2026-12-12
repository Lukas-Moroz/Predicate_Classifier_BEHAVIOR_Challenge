"""Render label and alignment checks for crops from one episode."""
from pathlib import Path
import sys

import cv2
import numpy as np
import pandas as pd

sample_file, output, kind = sys.argv[1:]
rows = pd.read_parquet(sample_file)
assert rows.episode_id.nunique() == 1
if kind == "open":
    rows = rows[rows.role.eq("target")].rename(columns={"label_raw": "label"})
    assert set(rows.label) == {0, 1}, "Expected a visible OPEN transition"
else:
    assert rows.label.isin([-1, 0, 1]).all()
    assert rows.label.isin([0, 1]).any(), "No known simulator truth"
chosen = []
for _, group in rows.groupby("label"):
    ordered = group.sort_values("frame")
    chosen.extend(ordered.iloc[np.linspace(0, len(ordered) - 1, min(len(ordered), 4), dtype=int)].to_dict("records"))
tiles = []
for row in chosen:
    video = cv2.VideoCapture(str(row["video_path"]))
    video.set(cv2.CAP_PROP_POS_FRAMES, int(row["frame"]))
    okay, frame = video.read()
    video.release()
    assert okay, (row["video_path"], row["frame"])
    crop = frame[int(row["crop_y0"]):int(row["crop_y1"]), int(row["crop_x0"]):int(row["crop_x1"])]
    assert crop.size, row
    tile = cv2.resize(crop, (160, 160))
    cv2.putText(tile, f"f{row['frame']}  y={row['label']}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (0, 255, 255), 1)
    tiles.append(tile)
assert tiles
target = Path(output)
temporary = target.with_suffix(".tmp.png")
assert cv2.imwrite(str(temporary), np.concatenate(tiles, axis=1)), temporary
temporary.replace(target)
