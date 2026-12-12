"""Detector-crop version of a samples.parquet (same schema, same row order, every row kept).

  make_detector_crops.py --samples SRC/samples.parquet --cache DET_CACHE_DIR --out OUT_DIR
                         [--tau T] [--pair-rule top1|contain] [--rows ids.parquet] [--allow-missing]

Output (OUT_DIR must not exist):
  samples.parquet          identical columns/dtypes/order to SRC; crop_x0..crop_y1 = detector crop (oracle padding
                           rule on the selected box / pair union); crop_source = "detector" for EVERY row;
                           flags += no_detection | no_detection_item | no_detection_container | degenerate_detection
                           (no_detection rows carry the full-frame crop (0, 0, W, H)); never dropped.
  detector_extra.parquet   sample_id, selected boxes + scores per noun, nouns, oracle crop (for audits), det flags
  manifest.json            inputs + sha256, cache config, tau, pair rule, counts
Missing cache frames are an error unless --allow-missing (then flag `detector_missing` + full frame).
Defaults for --tau / --pair-rule come from dev_sample/eval/summary.json ("selected"), see SELECTION_RULE.md.
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

import gcommon
from gcommon import W_HEAD, model_common, query_nouns
from croprule import detector_crop
from detect_frames import load_cache


def add_flags(old, new, sep):
    new = [f for f in new if f]
    if not new:
        return old
    return sep.join(([old] if old else []) + new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tau", type=float, default=None)
    ap.add_argument("--pair-rule", default=None, choices=["top1", "contain"])
    ap.add_argument("--rows", default=None)
    ap.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()

    sel_path = gcommon.HERE / "dev_sample/eval/summary.json"
    selected = json.loads(sel_path.read_text())["selected"] if sel_path.exists() else {}
    tau = a.tau if a.tau is not None else selected.get("tau")
    rule = a.pair_rule or selected.get("pair_rule")
    if tau is None or rule is None:
        raise SystemExit("no --tau/--pair-rule given and no dev_sample/eval/summary.json selection")

    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"refusing to overwrite existing {out}")
    src = pd.read_parquet(a.samples)                      # raw table: written back with its own dtypes/order
    chk = model_common.load_samples(a.samples)            # schema check + decode_frame
    assert (chk.sample_id.values == src.sample_id.values).all()
    src["gdecode_frame"] = chk.decode_frame.values
    if a.rows:
        ids = set(pd.read_parquet(a.rows, columns=["sample_id"]).sample_id)
        src = src[src.sample_id.isin(ids)].reset_index(drop=True)
        assert len(src) == len(ids), "some --rows ids are not in --samples"
    sep = "|" if src["flags"].fillna("").str.contains("|", regex=False).any() else ","

    cfg, frames, dets = load_cache(a.cache)
    processed = set(zip(frames.loc[frames.processed, "video_path"], frames.loc[frames.processed, "decode_frame"]))
    lut = {}
    if len(dets):
        for (v, f, p), g in dets.sort_values("rank").groupby(["video_path", "decode_frame", "prompt"], sort=False):
            lut.setdefault((v, int(f)), {})[p] = list(g[["x0", "y0", "x1", "y1", "score"]].itertuples(index=False,
                                                                                                    name=None))
    prompts = set(cfg["prompts"])

    res = src.copy()
    extra = []
    n_missing = 0
    new_crops, new_flags = [], []
    for r in src.itertuples(index=False):
        nouns = query_nouns(r.predicate, r.query_text)
        if not set(nouns) <= prompts:
            raise SystemExit(f"cache prompts {sorted(prompts)} lack nouns {nouns}")
        key = (r.video_path, int(r.gdecode_frame))
        if key not in processed:
            if not a.allow_missing:
                raise SystemExit(f"frame {key} not in detection cache {a.cache} (use --allow-missing to flag)")
            n_missing += 1
            dc = {"crop": (0, 0, W_HEAD, W_HEAD), "boxes": [None] * len(nouns), "scores": [None] * len(nouns),
                  "flags": ["detector_missing"]}
        else:
            dc = detector_crop(nouns, lut.get(key, {}), tau, rule)
        new_crops.append(dc["crop"])
        new_flags.append(add_flags(r.flags if isinstance(r.flags, str) else "", dc["flags"], sep))
        e = {"sample_id": r.sample_id, "nouns": ",".join(nouns), "det_flags": "|".join(dc["flags"]),
             "oracle_x0": r.crop_x0, "oracle_y0": r.crop_y0, "oracle_x1": r.crop_x1, "oracle_y1": r.crop_y1,
             "oracle_crop_source": r.crop_source}
        for i, role in enumerate(["obj", "cont"] if len(nouns) == 2 else ["obj"]):
            b = dc["boxes"][i]
            e.update({f"{role}_noun": nouns[i], f"{role}_score": dc["scores"][i],
                      **{f"{role}_{k}": (None if b is None else float(b[j])) for j, k in enumerate("x0 y0 x1 y1".split())}})
        extra.append(e)
    for j, c in enumerate(["crop_x0", "crop_y0", "crop_x1", "crop_y1"]):
        res[c] = pd.array([cr[j] for cr in new_crops], dtype=src[c].dtype)
    res["crop_source"] = "detector"
    res["flags"] = new_flags
    res = res.drop(columns=["gdecode_frame"])
    assert list(res.columns) == [c for c in pd.read_parquet(a.samples).columns]
    out.mkdir(parents=True)
    res.to_parquet(out / "samples.parquet", index=False)
    pd.DataFrame(extra).to_parquet(out / "detector_extra.parquet", index=False)
    model_common.load_samples(out / "samples.parquet")   # must still satisfy the shared schema
    ef = pd.DataFrame(extra).det_flags
    man = {"source_samples": str(Path(a.samples).resolve()), "source_sha256": model_common.sha256_file(a.samples),
           "rows_filter": a.rows, "cache": str(Path(a.cache).resolve()), "cache_config": cfg, "tau": tau,
           "pair_rule": rule, "selection_file": str(sel_path) if selected else None, "n_rows": len(res),
           "n_no_detection": int(ef.str.contains("no_detection", regex=False).sum()),
           "n_no_detection_full": int((ef == "no_detection").sum()),
           "n_detector_missing": n_missing, "flag_separator": sep,
           "output_sha256": {p.name: model_common.sha256_file(p) for p in sorted(out.glob("*.parquet"))}}
    (out / "manifest.json").write_text(json.dumps(man, indent=1, default=str) + "\n")
    print(json.dumps({k: man[k] for k in ("n_rows", "n_no_detection", "n_no_detection_full", "n_detector_missing",
                                          "tau", "pair_rule")}), flush=True)


if __name__ == "__main__":
    sys.exit(main())
