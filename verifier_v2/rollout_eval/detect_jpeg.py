"""Open-vocabulary detector (grounding/detector.py, the SELECTED OWLv2, unchanged) over the head JPEGs of a rollout table
-> detection cache in the SAME on-disk format as grounding/detect_frames.py (so grounding.detect_frames.load_cache reads it).
Cache keys: video_path := image_path, decode_frame := 0.  Resumable (finished chunks skipped; config must match).

  detect_jpeg.py --samples tables/oracle_v1/samples.parquet --out detections/oracle_v1 --snapshot $DETECTOR_SNAPSHOT \
      [--device cuda] [--batch 8] [--workers 6] [--chunk-frames 500] [--limit-frames N]
Prompts = every query noun of the table (e.g. radio, can of soda, trash can, fridge, tupperware). Non-privileged: only the
image and the query text are used. All logged head frames are processed (also those the oracle marks not_visible).
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np
import pandas as pd

G = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding")
sys.path.insert(0, str(G))
import gcommon  # noqa: E402
import detector as det  # noqa: E402


class ImgUnits:
    def __init__(self, units, snapshot, prompts):
        self.units, self.snapshot, self.prompts, self._prep = units, snapshot, prompts, None

    def __len__(self):
        return len(self.units)

    def __getitem__(self, i):
        from PIL import Image
        if self._prep is None:
            self._prep = det.Detector(self.snapshot, device="cpu", load_model=False)
        paths = self.units[i]
        frames = [np.asarray(Image.open(p).convert("RGB")) for p in paths]
        return paths, self._prep.prepare(frames, self.prompts)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", required=True); ap.add_argument("--out", required=True); ap.add_argument("--snapshot", required=True)
    ap.add_argument("--device", default="cpu"); ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--workers", type=int, default=2); ap.add_argument("--chunk-frames", type=int, default=500)
    ap.add_argument("--limit-frames", type=int, default=0)
    ap.add_argument("--threads", type=int, default=int(os.environ.get("OMP_NUM_THREADS", "8")))
    a = ap.parse_args()
    import torch
    torch.set_num_threads(a.threads)
    out = Path(a.out); (out / "chunks").mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(a.samples)
    prompts = gcommon.dataset_prompts(df)
    frames = pd.DataFrame({"video_path": sorted(df.image_path.unique())})
    frames["decode_frame"] = 0
    if a.limit_frames:
        frames = frames.iloc[:a.limit_frames].copy()
    frames["chunk"] = np.arange(len(frames)) // a.chunk_frames
    frames_sha = hashlib.sha256(pd.util.hash_pandas_object(frames, index=False).values.tobytes()).hexdigest()
    snap = Path(a.snapshot)
    cfg = {"snapshot": str(snap), "revision": snap.name, "prompts": prompts, "frames_sha256": frames_sha, "n_frames": int(len(frames)),
           "chunk_frames": a.chunk_frames, "score_floor": det.SCORE_FLOOR, "top_k": det.TOP_K, "nms_iou": det.NMS_IOU,
           "owl_template": det.OWL_TEMPLATE, "fp16": False, "samples": {str(Path(a.samples).resolve()): hashlib.sha256(Path(a.samples).read_bytes()).hexdigest()},
           "rows": None, "source": "rollout_eval/detect_jpeg.py (JPEG frames; video_path=image_path, decode_frame=0)"}
    cp = out / "config.json"
    if cp.exists():
        old = json.loads(cp.read_text()); diff = [k for k, v in cfg.items() if old.get(k) != v]
        if diff:
            raise SystemExit(f"config differs from existing {cp} (refusing to mix): {diff}")
    else:
        cp.write_text(json.dumps(cfg, indent=1) + "\n"); frames.to_parquet(out / "frames.parquet", index=False)
    print(json.dumps({k: cfg[k] for k in ("revision", "prompts", "n_frames", "chunk_frames")}), flush=True)
    model, n_chunks, t_start, done = None, int(frames.chunk.max()) + 1 if len(frames) else 0, time.time(), 0
    for c in range(n_chunks):
        path = out / "chunks" / f"chunk_{c:05d}.parquet"
        if path.exists():
            continue
        if model is None:
            model = det.Detector(snap, device=a.device)
        sub = frames[frames.chunk == c].video_path.tolist()
        units = [sub[i:i + a.batch] for i in range(0, len(sub), a.batch)]
        loader = torch.utils.data.DataLoader(ImgUnits(units, snap, prompts), batch_size=None, shuffle=False, num_workers=a.workers,
                                             prefetch_factor=(4 if a.workers else None))
        recs, t0 = [], time.time()
        for paths, prepared in loader:
            for p, r in zip(paths, model.run(prepared, prompts)):
                for pr, boxes in r.items():
                    for k, (x0, y0, x1, y1, s) in enumerate(boxes):
                        recs.append((p, 0, pr, k, x0, y0, x1, y1, s))
        d = pd.DataFrame(recs, columns=["video_path", "decode_frame", "prompt", "rank", "x0", "y0", "x1", "y1", "score"])
        tmp = path.with_suffix(".tmp"); d.to_parquet(tmp, index=False); os.replace(tmp, path)
        done += len(sub)
        print(json.dumps({"chunk": c, "of": n_chunks, "frames": len(sub), "boxes": len(d), "chunk_s": round(time.time() - t0, 1),
                          "frames_per_s": round(done / (time.time() - t_start), 3)}), flush=True)
    if all((out / "chunks" / f"chunk_{c:05d}.parquet").exists() for c in range(n_chunks)):
        (out / "DONE.json").write_text(json.dumps({"n_chunks": n_chunks, "n_frames": int(len(frames))}) + "\n"); print("DONE", out)


if __name__ == "__main__":
    main()
