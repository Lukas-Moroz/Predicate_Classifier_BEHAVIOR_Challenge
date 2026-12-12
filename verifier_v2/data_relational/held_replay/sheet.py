"""Validation sheet for held_state.parquet (pool tasks only; held-out task 85 not shown). Usage: sheet.py OUT.png"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageOps
V = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V / "model")); from common import decode_frames  # noqa
TS = V / "train_sets/inside_v2_truth"
s = pd.read_parquet(TS / "samples.parquet"); x = pd.read_parquet(TS / "samples_extra.parquet")[["sample_id", "cavity_margin_m"]]
h = pd.read_parquet(Path(__file__).parent / "held_state.parquet")
m = s.merge(x, on="sample_id").merge(h, on="sample_id"); m = m[m.split != "test_heldout_task"]
rng = np.random.default_rng(0)
near = m.cavity_margin_m.between(-0.05, 0)
groups = [("HELD@OPENING y0", m[(m.label == 0) & m.item_held & near], 8), ("held inside y1", m[(m.label == 1) & m.item_held], 4),
          ("not held near-rim y0", m[(m.label == 0) & ~m.item_held & near], 4), ("held far y0", m[(m.label == 0) & m.item_held & (m.cavity_margin_m < -0.3)], 4)]
picks = []
for name, c, k in groups:
    for i in rng.choice(len(c), min(k, len(c)), replace=False):
        r = c.iloc[i].copy(); r["grp"] = name; picks.append(r)
ch = pd.DataFrame(picks).reset_index(drop=True); tiles = {}
for path, g in ch.groupby("video_path"):
    for frame, rgb in decode_frames(path, g.frame.tolist()):
        for idx, r in g[g.frame == frame].iterrows():
            box = [int(r[c]) for c in ["crop_x0", "crop_y0", "crop_x1", "crop_y1"]]
            t = Image.new("RGB", (300, 260), "#191c20"); pv = ImageOps.contain(Image.fromarray(rgb).crop(box), (300, 196))
            t.paste(pv, ((300 - pv.width) // 2, 0)); d = ImageDraw.Draw(t)
            d.text((4, 200), f"{r.grp}  task{r.task_id} ep{r.episode_id} f{frame}", fill="yellow")
            d.text((4, 214), f"{r.args[:44]}", fill="white")
            d.text((4, 228), f"L={r.held_left[:20]} R={r.held_right[:20]}", fill="#9cf")
            d.text((4, 242), f"margin {r.cavity_margin_m*100:.1f} cm  label {r.label}", fill="white"); tiles[idx] = t
sh = Image.new("RGB", (1200, 260 * ((len(ch) + 3) // 4)), "#191c20")
for i, t in tiles.items(): sh.paste(t, (300 * (i % 4), 260 * (i // 4)))
sh.save(sys.argv[1]); print(len(tiles), "tiles")
