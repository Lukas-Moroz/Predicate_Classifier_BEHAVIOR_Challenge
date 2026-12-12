"""Contact sheet for the truth-label rule (Claude, 2026-12-01). Usage: crop_sheet_v2.py DATASET_DIR OUT.png [--seed N]
For each task: ontop label 1/0 unflagged, and label 1/0 under each flag (not_visible, offset_ambiguous, flicker, conflicting_referent),
plus the task-70 chicken/plate pair (needs_visual_check). No -1 labels exist in v2."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "model"))
from common import decode_frames  # noqa: E402

d, out = Path(sys.argv[1]), Path(sys.argv[2])
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 0
s = pd.read_parquet(d / "samples.parquet"); x = pd.read_parquet(d / "samples_extra.parquet")
s = s.join(x[["raw_row", "visible", "needs_visual_check"]])
rng = np.random.default_rng(seed)
picks = []
for task, g in s.groupby("task_id"):
    g = g[g.predicate == "ontop"]
    plain = g[g["flags"] == ""]
    groups = [("plain", plain)] + [(f, g[g["flags"].str.contains(f)]) for f in ("not_visible", "offset_ambiguous", "flicker", "conflicting_referent")]
    if task == 70:
        groups.append(("CHECK", g[g.needs_visual_check]))
    for name, c in groups:
        for label in (1, 0):
            c2 = c[c.label == label]
            for _ in range(2 if name in ("plain", "CHECK") else 1):
                if len(c2):
                    picks.append(c2.iloc[int(rng.integers(len(c2)))])
chosen = pd.DataFrame(picks).reset_index(drop=True)
tiles = {}
for path, group in chosen.groupby("video_path"):
    for frame, rgb in decode_frames(path, group.frame.tolist()):
        for idx, row in group[group.frame == frame].iterrows():
            box = [int(row[c]) for c in ["crop_x0", "crop_y0", "crop_x1", "crop_y1"]]
            tile = Image.new("RGB", (300, 250), "#191c20")
            preview = ImageOps.contain(Image.fromarray(rgb).crop(box), (300, 200))
            tile.paste(preview, ((300 - preview.width) // 2, 0))
            dr = ImageDraw.Draw(tile)
            dr.text((4, 202), f"ep{row.episode_id} f{frame} row{row.raw_row} label {row.label} {row['flags']}", fill="white")
            dr.text((4, 216), row.query_text, fill="white")
            dr.text((4, 230), f"{row.split} {row.phase_name[:34]}", fill="#9ab")
            tiles[idx] = tile
sheet = Image.new("RGB", (1200, 250 * ((len(tiles) + 3) // 4)), "#191c20")
for i, t in tiles.items():
    sheet.paste(t, (300 * (i % 4), 250 * (i // 4)))
sheet.save(out); print(len(tiles), "tiles ->", out)
