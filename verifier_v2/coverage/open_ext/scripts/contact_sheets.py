"""Per-task contact sheet of crop overlays for visual QC (green = projected closed-object box, yellow = crop).
Selection (seeded): 6 target-open, 6 target-closed, 6 distractor rows (unflagged where possible), and 6 target rows
from the dense window around one transition (flagged allowed). Usage: contact_sheets.py OUT_DIR"""
import sys
from pathlib import Path

import av
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

sys.path.insert(0, sys.path[0])
from common import DATA, TASKS  # noqa: E402
from tasks_config import NEW_TASKS  # noqa: E402

TW = 300


def pick(s, e):
    rng = np.random.default_rng(0)
    m = s.merge(e, on="sample_id")
    out = []
    clean = m[m["flags"] == ""]
    for q in [(clean.role == "target") & (clean.label == 1), (clean.role == "target") & (clean.label == 0),
              clean.role == "distractor"]:
        g = clean[q]
        if len(g):
            out.append(g.iloc[rng.choice(len(g), min(6, len(g)), replace=False)])
    tr = m[(m.role == "target") & (m.rows_to_flip <= 30)]
    if len(tr):
        ep, obj = tr.iloc[0].episode_id, tr.iloc[0].args
        g = tr[(tr.episode_id == ep) & (tr.args == obj)].sort_values("frame")
        g = g.iloc[np.linspace(0, len(g) - 1, min(6, len(g))).astype(int)]
        out.append(g)
    return pd.concat(out)


def frames_from(video, want):
    got = {}
    last = max(want)
    with av.open(video) as c:
        s = c.streams.video[0]
        s.thread_type = "AUTO"
        first = min(want)
        if first > 60:
            c.seek(int((first - 60) / 30 / s.time_base), stream=s, backward=True)
        for fr in c.decode(s):
            i = int(round(fr.pts * s.time_base * 30))
            if i in want:
                got[i] = fr.to_image()
            if i >= last:
                break
    return got


def main(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(exist_ok=True)
    s = pd.read_parquet(DATA / "samples.parquet")
    e = pd.read_parquet(DATA / "samples_extra.parquet")
    for t, g in s.groupby("task_id"):
        if t not in NEW_TASKS:  # existing tasks: see ../data/evidence/contact_sheets
            continue
        sel = pick(g, e)
        tiles = []
        for vp, gv in sel.groupby("video_path"):
            imgs = frames_from(vp, set(gv.frame.tolist()))
            for r in gv.itertuples():
                im = imgs[r.frame]
                full = im.copy()
                dr = ImageDraw.Draw(full)
                dr.rectangle([r.raw_x0, r.raw_y0, r.raw_x1, r.raw_y1], outline=(0, 255, 0), width=3)
                dr.rectangle([r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1], outline=(255, 255, 0), width=3)
                full = full.resize((TW, TW))
                crop = im.crop((r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1))
                crop.thumbnail((TW, TW))
                tile = Image.new("RGB", (2 * TW, TW + 36), (0, 0, 0))
                tile.paste(full, (0, 36))
                tile.paste(crop, (TW, 36))
                d2 = ImageDraw.Draw(tile)
                d2.text((4, 2), f"ep{r.episode_id} f{r.frame_in_episode} {r.args} [{r.role}]", fill=(255, 255, 255))
                d2.text((4, 18), f"label={r.label} frac={r.open_frac:.3f} {r.phase_name} {r.flags}"[:95],
                        fill=(255, 128, 128) if r.label == 1 else (128, 200, 255))
                tiles.append(tile)
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 2 * TW, rows * (TW + 36)), (40, 40, 40))
        for i, tl in enumerate(tiles):
            sheet.paste(tl, ((i % cols) * 2 * TW, (i // cols) * (TW + 36)))
        p = out_dir / f"contact_task{t:04d}.jpg"
        sheet.save(p, quality=85)
        print(p, len(tiles), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
