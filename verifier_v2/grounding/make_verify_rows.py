"""~50-row CPU-verification subset for run_detect.sh, drawn from dev-sample frames (so its detections can be compared
with the dev caches = determinism / code-path check). Whole frames, seed 0: open_hard ~20 rows, inside_v2 ~20,
toggled_v1 10. Writes cpu_verify/rows/rows_<dataset>.parquet."""
import numpy as np
import pandas as pd
import gcommon
from gcommon import model_common

OUT = gcommon.HERE / "cpu_verify" / "rows"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(0)
for ds, want in {"open_hard": 20, "inside_v2": 20, "toggled_v1": 10}.items():
    df = model_common.load_samples(gcommon.DATASETS[ds] / "samples.parquet")
    ids = set(pd.read_parquet(gcommon.HERE / f"dev_sample/rows_{ds}.parquet").sample_id)
    df = df[df.sample_id.isin(ids)]
    keys = sorted(set(zip(df.video_path, df.decode_frame)))
    order = rng.permutation(len(keys))
    chosen, n = [], 0
    for i in order:
        k = keys[i]
        m = int(((df.video_path == k[0]) & (df.decode_frame == k[1])).sum())
        if n + m > want:
            continue
        chosen.append(k); n += m
        if n == want:
            break
    sel = df[[ (v, f) in set(chosen) for v, f in zip(df.video_path, df.decode_frame)]]
    sel[["sample_id"]].to_parquet(OUT / f"rows_{ds}.parquet", index=False)
    print(ds, "rows", len(sel), "frames", len(chosen))
