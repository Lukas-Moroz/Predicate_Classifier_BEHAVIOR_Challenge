"""Decode + crop + resize the plan's rows ONCE into a uint8 memmap (CPU only; resumable).

cache/crops_u8.npy : uint8 [n, 3, 384, 384]  = SiglipImageProcessor(do_rescale=False, do_normalize=False) output of the
                     oracle crop (PIL bicubic squash to 384x384); rescale+normalise happen at train time (verified bit-exact
                     against the full processor by `ft.py smoke` / `build_cache.py --verify`).
cache/index.parquet: cache_row <-> sample_id (row order = plan/subset.parquet order)
cache/units/NNNNN  : one marker per finished work unit (video, <=unit_frames frames). Re-running skips finished units.
cache/DONE.json    : written last.
"""
import argparse
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import ftlib as F

_G = {}


def _init(cache_dir, processor_dir):
    from transformers import AutoImageProcessor

    _G["proc"] = AutoImageProcessor.from_pretrained(processor_dir, local_files_only=True, use_fast=False)
    _G["mm"] = np.load(Path(cache_dir) / "crops_u8.npy", mmap_mode="r+")
    _G["dir"] = Path(cache_dir)


def to_u8(proc, pil):
    pv = proc(images=[pil], return_tensors="np", do_rescale=False, do_normalize=False)["pixel_values"][0]
    u8 = pv.astype(np.uint8)
    if not np.array_equal(u8.astype(pv.dtype), pv):
        raise AssertionError("resized crop is not integer-valued")
    return u8


def _unit(job):
    from PIL import Image

    from common import decode_frames

    uid, video, frames, rows = job            # rows: list of (cache_row, decode_frame, x0, y0, x1, y1)
    marker = _G["dir"] / "units" / f"{uid:05d}"
    if marker.exists():
        return uid, 0
    by_frame = {}
    for r in rows:
        by_frame.setdefault(int(r[1]), []).append(r)
    n = 0
    for idx, rgb in decode_frames(video, frames):
        h, w = rgb.shape[:2]
        for cr, _, x0, y0, x1, y1 in by_frame.pop(idx):
            if x1 > w or y1 > h:
                raise ValueError(f"crop {(x0, y0, x1, y1)} exceeds {w}x{h}: {video}")
            _G["mm"][cr] = to_u8(_G["proc"], Image.fromarray(rgb[y0:y1, x0:x1]))
            n += 1
    if by_frame:
        raise AssertionError(f"{video}: frames never decoded: {sorted(by_frame)[:5]}")
    _G["mm"].flush()
    marker.write_text(str(n))
    return uid, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(F.EXP / "cache"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--unit-frames", type=int, default=64)
    ap.add_argument("--max-rows", type=int, default=0, help="CPU tests: first N plan rows only (spread over folds)")
    ap.add_argument("--plan", default=str(F.plan_dir()))
    ap.add_argument("--verify", type=int, default=0, help="after/instead of building: compare N cached crops with the full processor")
    a = ap.parse_args()
    out = Path(a.out)
    plan_meta = json.loads((Path(a.plan) / "PLAN.json").read_text())
    sub = pd.read_parquet(Path(a.plan) / "subset.parquet")
    if a.max_rows:
        sub = sub.iloc[np.linspace(0, len(sub) - 1, a.max_rows).astype(int)].reset_index(drop=True)
    enc = json.loads((F.V2 / "encoder" / "ENCODER.json").read_text())
    definition = {"plan_sha256": plan_meta["subset_sha256"], "n_rows": int(len(sub)), "max_rows": a.max_rows,
                  "unit_frames": a.unit_frames, "image_size": F.IMG, "layout": "uint8 [n,3,384,384] CHW",
                  "encoder_revision": enc["revision"]}
    if (out / "DONE.json").exists():
        old = json.loads((out / "DONE.json").read_text())["definition"]
        if old != definition:
            raise SystemExit(f"{out}/DONE.json has a different definition; refusing to reuse or overwrite:\n{old}\nvs\n{definition}")
        F.log("cache already complete:", out)
    else:
        out.mkdir(parents=True, exist_ok=True)
        (out / "units").mkdir(exist_ok=True)
        dpath = out / "definition.json"
        if dpath.exists() and json.loads(dpath.read_text()) != json.loads(json.dumps(definition)):
            raise SystemExit(f"{dpath} differs from this run's definition; refusing to mix")
        F.atomic_write_json(dpath, definition)
        sub[["sample_id"]].assign(cache_row=np.arange(len(sub))).to_parquet(out / "index.parquet")
        mmp = out / "crops_u8.npy"
        if not mmp.exists():
            np.lib.format.open_memmap(mmp, mode="w+", dtype=np.uint8, shape=(len(sub), 3, F.IMG, F.IMG)).flush()
        jobs, uid = [], 0
        for video, g in sub.groupby("video_path", sort=True):
            frames = np.unique(g.decode_frame.to_numpy())
            for i in range(0, len(frames), a.unit_frames):
                fr = frames[i:i + a.unit_frames]
                gg = g[g.decode_frame.isin(fr)]
                rows = [(int(ix), int(r.decode_frame), int(r.crop_x0), int(r.crop_y0), int(r.crop_x1), int(r.crop_y1))
                        for ix, r in zip(gg.index, gg.itertuples(index=False))]
                jobs.append((uid, video, [int(f) for f in fr], rows))
                uid += 1
        todo = [j for j in jobs if not (out / "units" / f"{j[0]:05d}").exists()]
        F.log(f"rows={len(sub)} frames={sub.groupby(['video_path', 'decode_frame']).ngroups} units={len(jobs)} todo={len(todo)} "
              f"workers={a.workers} out={out}")
        t0, done = time.time(), 0
        with mp.get_context("fork").Pool(a.workers, initializer=_init, initargs=(str(out), enc["snapshot_path"])) as pool:
            for k, (u, n) in enumerate(pool.imap_unordered(_unit, todo), 1):
                done += n
                if k % 10 == 0 or k == len(todo):
                    el = time.time() - t0
                    F.log(f"units {k}/{len(todo)} crops {done} {done / max(el, 1e-9):.1f} crops/s elapsed {el:.0f}s")
        missing = [j[0] for j in jobs if not (out / "units" / f"{j[0]:05d}").exists()]
        if missing:
            raise SystemExit(f"{len(missing)} units unfinished")
        F.atomic_write_json(out / "DONE.json", {"definition": definition, "finished": time.strftime("%F %T"),
                                                "seconds_this_invocation": time.time() - t0})
        F.log("cache DONE", out)
    if a.verify:
        verify(out, sub, enc["snapshot_path"], a.verify)


def verify(out, sub, snap, n):
    from PIL import Image
    from transformers import AutoImageProcessor

    from common import decode_frames

    proc = AutoImageProcessor.from_pretrained(snap, local_files_only=True, use_fast=False)
    mm = np.load(Path(out) / "crops_u8.npy", mmap_mode="r")
    pick = sub.iloc[np.linspace(0, len(sub) - 1, min(n, len(sub))).astype(int)]
    worst = 0.0
    for ix, r in pick.iterrows():
        (_, rgb), = list(decode_frames(r.video_path, [int(r.decode_frame)]))
        full = proc(images=[Image.fromarray(rgb[int(r.crop_y0):int(r.crop_y1), int(r.crop_x0):int(r.crop_x1)])],
                    return_tensors="np")["pixel_values"][0]
        x = mm[ix].astype(np.float32) * np.float32(proc.rescale_factor)
        x = (x - 0.5) / 0.5
        worst = max(worst, float(np.abs(x - full).max()))
    F.log(f"verify: {len(pick)} cached crops vs full SiglipImageProcessor, max |diff| = {worst:.3e}")
    if worst > 1e-5:
        raise SystemExit("cached crops differ from the processor output")


if __name__ == "__main__":
    sys.exit(main())
