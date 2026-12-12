"""Refit the M2-selected so400m GC config on ALL non-held-out pool rows (pool & usable) for rollout scoring. CPU, ~1 min.
Never reads held-out rows into the fit (asserted). Writes heads/so400m_GC_mlp64_do0.5_wd0.01_ep20_pool.pt (refuses to overwrite).
Sanity: first refits LOTO fold `--check-task` and compares to the stored spatial_loto OOF logits (must be ~bitwise equal).
  bash ../pyrun.sh spatial_so400m/fit_head_gc.py   (from rollout_eval/)"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RE = HERE.parent
V2 = RE.parent
SPL = V2 / "model/experiments/spatial_loto"
sys.path.insert(0, str(SPL)); sys.path.insert(0, str(RE))
import splib as S  # noqa: E402  (puts v3_joint + model/ on sys.path)
import torch  # noqa: E402

TAG = "siglip-so400m-p14-384"
RUNS = SPL / "runs" / TAG


def main(a):
    out = HERE / "heads" / f"so400m_{a.config}_pool.pt"
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    from common import set_determinism
    torch.set_num_threads(a.threads)
    det = set_determinism(S.FIXED["seed"], "strict")
    m2 = json.loads((SPL / "final_m2/m2_selection.json").read_text())
    ch = m2["chosen"]
    assert ch["source"] == TAG and ch["config_id"] == a.config, (ch["source"], ch["config_id"])
    cfg = ch["config"]
    L = S.load_all(TAG, local="pool")
    dl, meta = L["dl"], L["meta"]
    held = set(meta["heldout_tasks"])
    assert set(dl.split) <= {"train", "val"}, set(dl.split)
    assert not dl.task_id.isin(held).any(), "held-out task rows in the pool"
    X = L["inp"].pooled(S.INPUTS[cfg["input"]]["c"])
    y = L["y"]
    sel = (dl.pool & dl.usable).to_numpy()
    # ---- sanity: one LOTO fold reproduces the stored OOF logits
    rec = None
    for line in (RUNS / "oof_results.jsonl").read_text().splitlines():
        r = json.loads(line) if line.strip() else None
        if r and r["config_id"] == a.config and r["task_id"] == a.check_task:
            rec = r
    t = a.check_task
    tr = torch.from_numpy(np.flatnonzero(sel & (dl.task_id != t).to_numpy()))
    te = torch.from_numpy(np.flatnonzero((dl.task_id == t).to_numpy()))
    assert len(tr) == rec["train_rows"] and len(te) == rec["n_pred_rows"], "fold rows differ from the stored LOTO fit"
    lg, _, sinfo = S.L3.fit_predict(cfg, X, y, tr, te, snapshot_epochs=(5,))
    ref = np.load(RUNS / "oof_preds" / rec["oof_file"])
    d = float(np.abs(lg - ref).max()); corr = float(np.corrcoef(lg, ref)[0, 1])
    l0 = abs(sinfo["epoch_train_loss"][0] - rec["epoch_train_loss"][0])
    print(f"sanity: refit fold task {t}: max|logit - stored OOF| = {d:.3e}, mean {float(np.abs(lg - ref).mean()):.3e}, corr {corr:.6f}, "
          f"|epoch-1 loss diff| {l0:.1e} over {len(ref)} rows (bitwise equality needs the same CPU type; drift across nodes is "
          f"float non-associativity over 20 epochs)", flush=True)
    assert l0 < 1e-6 and corr > 0.999, (l0, corr)
    # ---- full pool refit
    tr = torch.from_numpy(np.flatnonzero(sel))
    lg, model, info = S.L3.fit_predict(cfg, X, y, tr, tr)
    import thr_v2
    thr_v2.V3 = RUNS          # same rule, this config's LOTO OOF pool (non-held-out only)
    v2 = thr_v2.derive(a.config)
    fj = json.loads((Path(L["dirs"][0]) / "features.json").read_text())
    enc = {k: fj["encoder"][k] for k in ("model_id", "revision", "sha256")}
    ck = {"config": cfg, "input": cfg["input"], "source": TAG, "fixed": S.FIXED, "state_dict": model.state_dict(), "d_in": int(X.shape[1]),
          "encoder": enc, "thresholds_logit": ch["thresholds_logit"],
          "thresholds_logit_v2": {p: v["threshold_logit"] for p, v in v2.items()}, "threshold_rule_v2": v2,
          "m2_selection": str(SPL / "final_m2/m2_selection.json"), "heldout_tasks_excluded": sorted(held),
          "train_rows": info["train_rows"], "train_pos": info["train_pos"], "pos_weight": info["pos_weight"],
          "epoch_train_loss": info["epoch_train_loss"], "determinism": det, "sanity_fold": {"task": t, "max_abs_diff": d, "corr": corr, "epoch1_loss_absdiff": l0},
          "feature_dirs": L["dirs"], "EXPLORATORY_rollout_use_only": True}
    out.parent.mkdir(exist_ok=True)
    torch.save(ck, out)
    print(json.dumps({k: ck[k] for k in ("thresholds_logit", "thresholds_logit_v2", "train_rows", "train_pos", "d_in")}, indent=1))
    print("saved", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="GC_mlp64_do0.5_wd0.01_ep20")
    ap.add_argument("--check-task", type=int, default=70)
    ap.add_argument("--threads", type=int, default=3)
    main(ap.parse_args())
