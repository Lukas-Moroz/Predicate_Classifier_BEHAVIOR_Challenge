"""Detector-crop variant of a rollout table (grounding/make_detector_crops.py logic, JPEG cache keys).
Same columns/order/sample_ids as the oracle table; crop_x0..y1 = detector crop (grounding/croprule.detector_crop with the
SELECTED tau/pair rule from grounding/dev_sample/eval/summary.json); crop_source='detector' for EVERY row; flags += no_detection*
(no_detection rows get the full-frame crop (0,0,720,720)); the ORACLE flags (incl. not_visible) are kept so that the same
visible-row mask can be used for scoring (that mask is an evaluation mask only, the crop itself is non-privileged).
  make_detector_table.py --samples tables/oracle_v1 --cache detections/oracle_v1 --out tables/detector_v1
Rows whose frame is absent from the cache are an error unless --allow-missing (-> flag detector_missing, full frame).
"""
import argparse, hashlib, json, sys
from pathlib import Path
import pandas as pd

G = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding")
sys.path.insert(0, str(G))
import gcommon  # noqa: E402
from croprule import detector_crop  # noqa: E402
from detect_frames import load_cache  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", required=True, help="oracle table DIR (samples.parquet + sidecar)")
    ap.add_argument("--cache", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--tau", type=float, default=None); ap.add_argument("--pair-rule", default=None, choices=["top1", "contain"])
    ap.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()
    out, src_dir = Path(a.out), Path(a.samples)
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    sel = json.loads((G / "dev_sample/eval/summary.json").read_text())["selected"]
    tau = a.tau if a.tau is not None else sel["tau"]; rule = a.pair_rule or sel["pair_rule"]
    src = pd.read_parquet(src_dir / "samples.parquet")
    cfg, frames, dets = load_cache(a.cache)
    processed = set(frames.loc[frames.processed, "video_path"])
    lut = {}
    for (v, p), g in dets.sort_values("rank").groupby(["video_path", "prompt"], sort=False):
        lut.setdefault(v, {})[p] = list(g[["x0", "y0", "x1", "y1", "score"]].itertuples(index=False, name=None))
    prompts, res, extra, crops, flags, miss = set(cfg["prompts"]), src.copy(), [], [], [], 0
    for r in src.itertuples(index=False):
        nouns = gcommon.query_nouns(r.predicate, r.query_text)
        if not set(nouns) <= prompts:
            raise SystemExit(f"cache prompts lack {nouns}")
        if r.image_path not in processed:
            if not a.allow_missing:
                raise SystemExit(f"frame {r.image_path} not in cache")
            miss += 1
            dc = {"crop": (0, 0, 720, 720), "boxes": [None] * len(nouns), "scores": [None] * len(nouns), "flags": ["detector_missing"]}
        else:
            dc = detector_crop(nouns, lut.get(r.image_path, {}), tau, rule)
        crops.append(dc["crop"])
        flags.append("|".join(([r.flags] if r.flags else []) + dc["flags"]))
        e = {"sample_id": r.sample_id, "nouns": ",".join(nouns), "det_flags": "|".join(dc["flags"]),
             "oracle_x0": r.crop_x0, "oracle_y0": r.crop_y0, "oracle_x1": r.crop_x1, "oracle_y1": r.crop_y1}
        for i, role in enumerate(["obj", "cont"] if len(nouns) == 2 else ["obj"]):
            b = dc["boxes"][i]
            e.update({f"{role}_noun": nouns[i], f"{role}_score": dc["scores"][i]})
            e.update({f"{role}_{k}": (None if b is None else float(b[j])) for j, k in enumerate(("x0", "y0", "x1", "y1"))})
        extra.append(e)
    for j, c in enumerate(["crop_x0", "crop_y0", "crop_x1", "crop_y1"]):
        res[c] = pd.array([cr[j] for cr in crops], dtype=src[c].dtype)
    res["crop_source"] = "detector"; res["flags"] = flags
    out.mkdir(parents=True)
    res.to_parquet(out / "samples.parquet", index=False)
    pd.DataFrame(extra).to_parquet(out / "detector_extra.parquet", index=False)
    for f in ("samples_extra.parquet", "episodes.parquet"):  # sidecars are keyed by sample_id/episode: copy unchanged
        (out / f).write_bytes((src_dir / f).read_bytes())
    ef = pd.DataFrame(extra).det_flags
    man = {"source_table": str(src_dir.resolve()), "cache": str(Path(a.cache).resolve()), "tau": tau, "pair_rule": rule, "n_rows": len(res),
           "n_no_detection": int(ef.str.contains("no_detection", regex=False).sum()), "n_detector_missing": miss,
           "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob("*.parquet"))}}
    (out / "manifest.json").write_text(json.dumps(man, indent=1) + "\n"); print(json.dumps(man))


if __name__ == "__main__":
    main()
