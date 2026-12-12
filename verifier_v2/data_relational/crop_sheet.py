"""Contact sheet of RGB crops for a relational dataset dir (Claude, 2026-12-01). Usage: crop_sheet.py DATASET_DIR OUT.png [--seed N]
Rows: for each of a few episodes, ontop at label 1 / 0 / -1 plus one nextto and one under, spread over time."""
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
s = s.join(x[["raw_row", "visible"]])
rng = np.random.default_rng(seed)
picks = []
for (task, ep), g in s.groupby(["task_id", "episode_id"]):
    if ep not in sorted(s.episode_id.unique())[::max(1, s.episode_id.nunique() // 4)][:4]:
        continue
    for pred, label in (("ontop", 1), ("ontop", 0), ("ontop", -1), ("nextto", 1), ("under", 0), ("touching", 1)):
        c = g[(g.predicate == pred) & (g.label == label)]
        if len(c):
            picks.append(c.iloc[int(rng.integers(len(c)))])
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
