"""Stratified ~300-frame grounding dev sample, drawn ONLY from the LOTO selection pool (split in {train, val},
label != -1), so that detector / crop-rule choices never touch test_episode or test_heldout_task (PROTOCOL_V3).

Strata (rows are drawn per stratum, then EVERY pool row of the same dataset in the drawn frames is evaluated, so
frames with several same-category instances are kept whole):
  open_hard : object_category x role                 6 strata x 20 frames = 120
  inside_v2 : object_category pair (pool)              ~100 frames, equal per pair
  toggled_v1: object_category (pool)                   ~80 frames, equal per category
Output: dev_sample/{rows_<ds>.parquet (sample_id), sample_frames.parquet, manifest.json}. Seed 0.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import gcommon
from gcommon import model_common

SEED = 0
TARGET_FRAMES = {"open_hard": 120, "inside_v2": 100, "toggled_v1": 80}
OUT = gcommon.HERE / "dev_sample"


def main():
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    manifest = {"seed": SEED, "pool": "split in {train,val} and label != -1", "datasets": {}}
    allframes = []
    for name, d in gcommon.DATASETS.items():
        df = model_common.load_samples(d / "samples.parquet")
        x = pd.read_parquet(d / "samples_extra.parquet")
        if "role" in x.columns:
            df = df.merge(x[["sample_id", "role"]], on="sample_id", how="left", validate="one_to_one")
        else:
            df["role"] = "target"
        pool = df[df.split.isin(["train", "val"]) & (df.label != -1)].copy()
        pool["fkey"] = pool.video_path + "#" + pool.decode_frame.astype(str)
        strat = ["object_category", "role"] if name == "open_hard" else ["object_category"]
        groups = sorted(pool.groupby(strat).groups)
        per = int(np.ceil(TARGET_FRAMES[name] / len(groups)))
        chosen = []
        for key in groups:
            g = pool.set_index(strat).loc[[key]] if len(strat) > 1 else pool[pool.object_category == key]
            fk = sorted(set(g.fkey) - set(chosen))
            pick = rng.choice(len(fk), size=min(per, len(fk)), replace=False)
            chosen += [fk[i] for i in sorted(pick)]
        chosen = chosen[:TARGET_FRAMES[name]] if len(chosen) > TARGET_FRAMES[name] else chosen
        rows = pool[pool.fkey.isin(chosen)]
        rows[["sample_id"]].to_parquet(OUT / f"rows_{name}.parquet", index=False)
        allframes.append(pd.DataFrame({"dataset": name, "fkey": sorted(set(chosen))}))
        manifest["datasets"][name] = {
            "samples": str(d / "samples.parquet"), "samples_sha256": model_common.sha256_file(d / "samples.parquet"),
            "strata": [list(k) if isinstance(k, tuple) else k for k in groups], "frames_per_stratum": per,
            "frames": len(set(chosen)), "rows": len(rows),
            "rows_by_category": rows.object_category.value_counts().to_dict(),
            "rows_by_role": rows.role.value_counts().to_dict(), "rows_by_split": rows.split.value_counts().to_dict(),
            "tasks": sorted(rows.task_name.unique())}
    pd.concat(allframes).to_parquet(OUT / "sample_frames.parquet", index=False)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, default=str) + "\n")
    print(json.dumps(manifest, indent=1, default=str))


if __name__ == "__main__":
    main()
