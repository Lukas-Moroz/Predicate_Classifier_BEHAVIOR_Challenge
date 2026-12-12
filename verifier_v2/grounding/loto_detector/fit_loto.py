"""Fit the v3_joint-selected config under LOTO with detector-crop features. Imports v3_joint/loto_v3.py (not edited).
  python fit_loto.py det            -> oof_det/<cfg>__task<T>.npy  (resumable)
  python fit_loto.py oracle_check T -> refit oracle features on fold T, compare with v3_joint's stored OOF
"""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
V3 = V2 / "model/experiments/v3_joint"
sys.path.insert(0, str(V3))
import numpy as np, pandas as pd, torch                      # noqa: E402
import loto_v3 as L                                          # noqa: E402

CFG = "A_mlp256_do0.5_wd0.01_ep20"
F = V2 / "model/features"
DET = [f"{F}/40cd097b8b75a743/features.pt::{HERE}/tables/open_hard/samples.parquet",
       f"{F}/32bd5e41ad55a408/features.pt::{HERE}/tables/inside_v2/samples.parquet",
       f"{F}/77044bf2a8e3e061/features.pt::{HERE}/tables/toggled_v1/samples.parquet"]
THREADS = 3


def main():
    mode = sys.argv[1]
    cfg = {c["id"]: c for c in L.all_configs()}[CFG]
    assert json.loads((V3 / "selection.json").read_text())["selected"]["config_id"] == CFG
    sources = L.parse_sources(L.DEFAULT_SOURCES if mode == "oracle_check" else DET)
    from common import set_determinism
    torch.set_num_threads(THREADS); set_determinism(L.FIXED["seed"], "strict")
    df, X, _, meta = L.load_data(sources)
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    idx = L.build_pred_index(df)
    old = pd.read_parquet(V3 / "pred_index.parquet")
    same = [c for c in idx.columns if c != "flags"]
    assert idx.reset_index(drop=True)[same].equals(old.reset_index(drop=True)[same]), "rows differ from v3_joint"
    folds = L.folds(df)
    print("folds", folds, "pool usable", int((df.pool & df.usable).sum()), flush=True)
    out = HERE / ("oof_det" if mode == "det" else "oracle_check"); out.mkdir(exist_ok=True)
    tasks = [int(x) for x in sys.argv[2:]] if sys.argv[2:] else folds
    sel = (df.pool & df.usable).to_numpy()
    for t in tasks:
        f = out / f"{CFG}__task{t}.npy"
        if f.exists():
            continue
        tr = torch.from_numpy(np.flatnonzero(sel & (df.task_id != t).to_numpy()))
        te = np.flatnonzero(L.pred_rows(df) & (df.task_id == t).to_numpy())
        t0 = time.time()
        lg, _, info = L.fit_predict(cfg, X["A"], y, tr, torch.from_numpy(te))
        np.save(f, lg.astype(np.float32))
        (out / f"{CFG}__task{t}.json").write_text(json.dumps({k: v for k, v in info.items() if k != "snapshots"}))
        print(f"task {t}: {len(tr)} train, {len(te)} pred, {time.time()-t0:.0f}s", flush=True)
        if mode == "oracle_check":
            ref = np.load(V3 / "oof_preds" / f"{CFG}__task{t}.npy")
            print("oracle refit vs stored: max |diff| =", float(np.abs(ref - lg).max()), flush=True)
    (out / f"meta_{tasks[0]}.json").write_text(json.dumps({"sources": meta["sources"], "threads": THREADS}, indent=1, default=str))


main()
