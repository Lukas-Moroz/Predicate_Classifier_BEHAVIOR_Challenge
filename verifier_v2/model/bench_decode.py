"""CPU benchmark of the extract_features decode+crop+preprocess path (no encoder): crops/s for N workers.
Usage: bench_decode.py SAMPLES N_ROWS WORKERS"""
import sys, time
import torch
from torch.utils.data import DataLoader
from transformers import AutoImageProcessor
from common import load_samples, read_json, DEFAULT_ENCODER_JSON
from extract_features import CropStream, make_units

if __name__ == "__main__":
    df = load_samples(sys.argv[1])
    n, w = int(sys.argv[2]), int(sys.argv[3])
    # contiguous dense block: first n rows of each of the first 3 videos (realistic sequential access)
    vids = sorted(df.video_path.unique())[:3]
    df = df[df.video_path.isin(vids)].sort_values(["video_path", "decode_frame"]).groupby("video_path").head(n // 3)
    df = df.reset_index(drop=True)
    proc = AutoImageProcessor.from_pretrained(read_json(DEFAULT_ENCODER_JSON)["snapshot_path"], local_files_only=True, use_fast=False)
    units = make_units(df, 512)
    dl = DataLoader(CropStream(df, units, proc), batch_size=64, num_workers=w,
                    multiprocessing_context="fork" if w else None, prefetch_factor=4 if w else None)
    t = time.time(); k = 0; first = None
    for pos, pv in dl:
        if first is None: first = time.time() - t; t1 = time.time(); k0 = len(pos)
        k += len(pos)
    el = time.time() - t1
    print(f"rows={len(df)} unique_frames={df.decode_frame.nunique()} span={df.groupby('video_path').decode_frame.agg(lambda s: s.max()-s.min()).sum()} "
          f"workers={w}: {k} crops, startup {first:.1f}s, steady {(k-k0)/el:.1f} crops/s, pv {tuple(pv.shape[1:])}")
