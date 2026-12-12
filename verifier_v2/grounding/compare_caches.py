"""Compare two detection caches on their common frames: top-1 box/score per (frame, prompt).
Usage: compare_caches.py CACHE_A CACHE_B"""
import json, sys
import pandas as pd
from detect_frames import load_cache
a, b = (load_cache(p)[2] for p in sys.argv[1:3])
k = ["video_path", "decode_frame", "prompt"]
ta, tb = (d[d["rank"] == 0] for d in (a, b))
m = ta.merge(tb, on=k, suffixes=("_a", "_b"), how="outer", indicator=True)
both = m[m._merge == "both"]
cols = ["x0", "y0", "x1", "y1"]
boxdiff = max((both[c + "_a"] - both[c + "_b"]).abs().max() for c in cols)
out = {"top1_pairs_common": int(len(both)), "only_in_a": int((m._merge == "left_only").sum()),
       "only_in_b": int((m._merge == "right_only").sum()),
       "max_abs_box_diff_px": float(boxdiff), "max_abs_score_diff": float((both.score_a - both.score_b).abs().max()),
       "frames_common": int(both[["video_path", "decode_frame"]].drop_duplicates().shape[0])}
print(json.dumps(out))
