"""Best-of-K experiment, step 1: the final demonstration-trained classifier.

Refits the configuration selected by the all-task strict leave-one-task-out run (strict.json) on EVERY usable
demonstration row of the 32-task pool (no task held out), and fixes one decision threshold per predicate from the
pooled out-of-fold demonstration predictions of that same configuration (best balanced accuracy).
No rollout data is read. Output format matches v3_joint final (config, fixed, state_dict, thresholds_logit) so the
existing rollout_eval scorer can load it.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

V = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V / "model" / "experiments" / "v3_joint"))
sys.path.insert(0, str(V / "model"))
import loto_v3 as L  # noqa: E402


def main():
    import torch

    from common import best_threshold, set_determinism, sha256_file, write_json

    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--loto", required=True, help="dir with strict.json, pred_index.parquet, oof_results.jsonl, oof_preds/")
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=6)
    a = ap.parse_args()
    out, loto = Path(a.out), Path(a.loto)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "classifier.pt").exists():
        raise SystemExit("classifier.pt exists; refusing to overwrite")
    torch.set_num_threads(a.threads)
    det = set_determinism(L.FIXED["seed"], "strict")
    strict = json.loads((loto / "strict.json").read_text())
    cfg = strict["selected"]["config"]
    cid = cfg["id"]
    L.log(f"selected config {cid}")

    # 1. thresholds from pooled out-of-fold demo predictions of the selected config
    idx = pd.read_parquet(loto / "pred_index.parquet")
    recs = {}
    for line in (loto / "oof_results.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r["config_id"] == cid:
                recs[int(r["task_id"])] = r
    task_all = idx.task_id.to_numpy()
    s = np.full(len(idx), np.nan)
    for t, r in recs.items():
        sel = np.flatnonzero(task_all == t)
        arr = np.load(loto / "oof_preds" / r["oof_file"])
        assert len(arr) == len(sel), (t, len(arr), len(sel))
        s[sel] = arr
    u = idx.usable.to_numpy().astype(bool) & np.isfinite(s)
    thr, thr_info = {}, {}
    for p in sorted(idx.predicate.unique()):
        m = u & (idx.predicate == p).to_numpy()
        yv = idx.label.to_numpy()[m]
        if len(np.unique(yv)) < 2:
            thr_info[p] = {"threshold_logit": None, "reason": "single class in usable demo rows", "rows": int(m.sum())}
            continue
        t_, b_ = best_threshold(yv, s[m])
        thr[p] = float(t_)
        thr_info[p] = {"threshold_logit": float(t_), "pooled_oof_bacc": float(b_), "rows": int(m.sum()),
                       "positives": int((yv == 1).sum())}
    write_json(out / "thresholds.json", {"config_id": cid, "rule": "pooled out-of-fold demo predictions, max balanced accuracy",
                                         "folds_used": sorted(recs), "per_predicate": thr_info})
    L.log("thresholds: " + json.dumps(thr))

    # 2. refit on every usable demo row
    df, X, _zs, meta = L.load_data(L.parse_sources([f"{a.features}::{a.samples}"]))
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    fitm = (df.pool & df.usable).to_numpy()
    tr = torch.from_numpy(np.flatnonzero(fitm))
    t0 = time.time()
    _, model, info = L.fit_predict(cfg, X[cfg["input"]], y, tr, tr[:1])
    info.pop("snapshots", None)
    torch.save({"config": cfg, "fixed": L.FIXED, "state_dict": model.state_dict(), "thresholds_logit": thr,
                "train_rows": "pool & usable: every demonstration row of all 32 development tasks, all predicates",
                **info, "sources": meta["sources"]}, out / "classifier.pt")
    write_json(out / "classifier.json", {"config": cfg, "refit": info, "fit_seconds": time.time() - t0,
                                         "train_rows": int(len(tr)), "determinism": det, "sources": meta["sources"],
                                         "features_sha256_prefix": Path(a.features).parent.name,
                                         "samples_sha256": sha256_file(a.samples),
                                         "rows_by_predicate": df[fitm].predicate.value_counts().to_dict(),
                                         "tasks": sorted(int(t) for t in df[fitm].task_id.unique())})
    L.log(f"refit {cid} on {len(tr)} rows in {time.time() - t0:.1f}s -> {out}/classifier.pt")


if __name__ == "__main__":
    main()
