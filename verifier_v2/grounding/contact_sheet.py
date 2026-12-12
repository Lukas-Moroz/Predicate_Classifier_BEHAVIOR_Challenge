"""Contact sheet of dev-sample rows: green = oracle reference box (unpadded), red = detector crop (padded),
orange = selected detector box(es). Usage: contact_sheet.py PER_ROW_PARQUET OUT_JPG [N=24]"""
import sys

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

from gcommon import model_common

per = pd.read_parquet(sys.argv[1])
out = sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 24
rng = np.random.default_rng(0)
pick = []
for ds, g in per.groupby("dataset"):
    pick.append(g.iloc[np.sort(rng.choice(len(g), size=min(n // 3, len(g)), replace=False))])
per = pd.concat(pick)
per[["video_path", "decode_frame"]] = per.frame_key.str.rsplit("#", n=1, expand=True)
per["decode_frame"] = per.decode_frame.astype(int)
tiles = []
for video, g in per.groupby("video_path"):
    frames = dict(model_common.decode_frames(video, sorted(set(g.decode_frame))))
    for r in g.itertuples(index=False):
        im = Image.fromarray(frames[r.decode_frame]).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([r.ref_x0, r.ref_y0, r.ref_x1, r.ref_y1], outline=(0, 255, 0), width=4)
        d.rectangle([r.dc_x0, r.dc_y0, r.dc_x1, r.dc_y1], outline=(255, 0, 0), width=3)
        if hasattr(r, "b_x0") and not pd.isna(getattr(r, "b_x0", np.nan)):
            d.rectangle([r.b_x0, r.b_y0, r.b_x1, r.b_y1], outline=(255, 160, 0), width=3)
        d.rectangle([0, 0, 720, 44], fill=(0, 0, 0))
        d.text((6, 4), f"{r.dataset} {r.category} {r.role} lab={r.label} s={r.score if r.score == r.score else -1:.2f}",
               fill=(255, 255, 255))
        d.text((6, 24), f"IoU(top1,ref)={r.top1_iou:.2f} IoU(crop,oracle)={r.crop_iou_oracle:.2f} {r.det_flags}",
               fill=(255, 255, 255))
        tiles.append(im.resize((360, 360)))
cols = 6
rows = int(np.ceil(len(tiles) / cols))
sheet = Image.new("RGB", (cols * 360, rows * 360), (40, 40, 40))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 360, (i // cols) * 360))
sheet.save(out, quality=85)
print("wrote", out, len(tiles))
