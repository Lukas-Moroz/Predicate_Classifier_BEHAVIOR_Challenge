"""QC contact sheet: for selected rows of a table, show the crop the verifier would see (top) and the full head frame with
the crop box (bottom thumbnail), captioned with step, truth label, flags.

  contact_sheet.py --table tables/oracle_v1 --run turning_on_radio_sel1 --episode turning_on_radio_306_0 \
      [--atom radio] [--mode even|last|held|first_vis|label1] [--n 16] --out crops_qc/x.jpg
Modes: vis_even = evenly spaced over the geometrically visible frames; even = evenly spaced over the episode; last = the last n frames; label1 = frames with truth 1 plus the n-1 before;
held = frames where a hand holds the first object of the atom (reads steps.jsonl); first_vis = first n visible frames.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rolllib as L  # noqa: E402


def pick(g, mode, n, ep_dir=None):
    g = g.sort_values("step").reset_index(drop=True)
    if mode == "even":
        return g.iloc[np.unique(np.linspace(0, len(g) - 1, n).astype(int))]
    if mode == "last":
        return g.iloc[-n:]
    if mode == "vis_even":
        m = g[g.geometric_visible]
        return m.iloc[np.unique(np.linspace(0, len(m) - 1, n).astype(int))]
    if mode == "first_vis":
        return g[g.geometric_visible].iloc[:n]
    if mode == "label1":
        i = np.flatnonzero(g.label.to_numpy() == 1)
        lo = max(i[0] - (n - len(i)), 0) if len(i) else 0
        return g.iloc[lo:lo + n] if not len(i) else g.iloc[lo:i[-1] + 1]
    if mode == "held":
        meta = json.loads((ep_dir / "meta.json").read_text())
        name = g.args.iloc[0].split(",")[0]
        held = {}
        for r in L.read_steps(ep_dir / "steps.jsonl"):
            held[r["t"]] = any(v == name for v in (r.get("held") or {}).values())
        m = g[g.step.map(held).fillna(False).astype(bool) & g.geometric_visible]
        return m.iloc[np.unique(np.linspace(0, len(m) - 1, n).astype(int))] if len(m) else m
    raise ValueError(mode)


def pick_steps(g, steps):
    g=g.sort_values("step"); return g[g.step.isin(steps)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--atom", default="")
    ap.add_argument("--mode", default="even")
    ap.add_argument("--n", type=int, default=16)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--steps", default="")
    ap.add_argument("--predicate", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t = Path(a.table)
    d = pd.read_parquet(t / "samples.parquet").merge(
        pd.read_parquet(t / "samples_extra.parquet")[["sample_id", "run", "episode", "step", "geometric_visible"]], on="sample_id")
    g = d[(d.run == a.run) & (d.episode == a.episode) & d.args.str.contains(a.atom)]
    if g.empty:
        raise SystemExit("no rows")
    ep_dir = L.RUNS / a.run / "shadow" / a.episode
    if a.predicate: g = g[g.predicate == a.predicate]
    sel = pick_steps(g, [int(x) for x in a.steps.split(",")]) if a.steps else pick(g, a.mode, a.n, ep_dir)
    CW, TH, CAP = 224, 112, 30
    cols = a.cols
    rows = (len(sel) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * CW, rows * (CW + TH + CAP)), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for k, r in enumerate(sel.itertuples()):
        im = Image.open(r.image_path).convert("RGB")
        box = (r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1)
        crop = im.crop(box)
        crop.thumbnail((CW, CW))
        x0, y0 = (k % cols) * CW, (k // cols) * (CW + TH + CAP)
        sheet.paste(crop, (x0, y0 + CAP))
        full = im.copy(); ImageDraw.Draw(full).rectangle(box, outline="red", width=6)
        full = full.resize((TH, TH)); sheet.paste(full, (x0, y0 + CAP + CW))
        dr.text((x0 + 3, y0 + 2), f"t={r.step} y={r.label} {r.flags or '-'}"[:36], fill=(255, 255, 0) if r.label == 1 else (255, 255, 255))
        dr.text((x0 + TH + 6, y0 + CAP + CW + 4), f"{r.args}\n{r.query_text}\ncrop {box}\n{r.crop_source}"[:150], fill=(180, 220, 255))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out, quality=88)
    print(a.out, len(sel), "cells")


if __name__ == "__main__":
    main()
