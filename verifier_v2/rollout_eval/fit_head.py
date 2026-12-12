"""Fit the v3_joint selected head (default A_mlp256_do0.5_wd0.01_ep20) on the FULL non-held-out pool, exactly as
model/experiments/v3_joint/loto_v3.py cmd_final does its refit (same load_data / fit_predict / seed / class weighting),
WITHOUT running cmd_final (no held-out evaluation, nothing written inside v3_joint).

Pool = split in {train, val}, task not in the held-out tasks {11, 85, 89}, label != -1, no near_occluder, no not_visible
(all three predicates: open_hard + inside_v2 + toggled_v1). Thresholds = pooled-LOTO-OOF per-predicate logit thresholds in
v3_joint/selection.json (selected.thresholds_logit). Checkpoint format = v3_joint final_eval/v3_selected.pt
(config, fixed, state_dict, thresholds_logit, ...) + `encoder` identity and `input` so score_rollouts.py can check it.

  bash pyrun.sh fit_head.py --threads 3 --out heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3 = HERE.parent / "model" / "experiments" / "v3_joint"
sys.path.insert(0, str(V3))
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402
import torch  # noqa: E402
import loto_v3 as V  # noqa: E402  (imports model/common.py, train.py; read-only)


def main(a):
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    sel = json.loads((V3 / "selection.json").read_text())
    cfg = sel["selected"]["config"]
    if a.config_id and a.config_id != cfg["id"]:
        cfg = next(r["config"] for r in sel["ranking"] if r["config"]["id"] == a.config_id)
    torch.set_num_threads(a.threads)
    from common import set_determinism
    det = set_determinism(V.FIXED["seed"], "strict")
    df, X, _, meta = V.load_data(V.parse_sources(V.DEFAULT_SOURCES))
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    fitm = (df.pool & df.usable).to_numpy()
    tr = torch.from_numpy(np.flatnonzero(fitm))
    assert not df.loc[fitm, "task_id"].isin(meta["heldout_tasks"]).any()
    assert set(df.loc[fitm, "split"]) <= {"train", "val"}
    t0 = time.time()
    _, model, info = V.fit_predict(cfg, X[cfg["input"]], y, tr, torch.arange(0, 8))
    print(f"fit {cfg['id']} on {len(tr)} pool rows ({int(info['train_pos'])} pos) in {time.time() - t0:.0f}s "
          f"threads={torch.get_num_threads()}; final epoch train loss {info['epoch_train_loss'][-1]:.4f}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"config": cfg, "input": cfg["input"], "fixed": V.FIXED, "state_dict": model.state_dict(),
                "thresholds_logit": sel["selected"]["thresholds_logit"],
                "thresholds_source": str(V3 / "selection.json"),
                "train_rows": "pool & usable (train/val splits, non-held-out tasks, open+inside+toggled_on), no near_occluder/not_visible/-1",
                "heldout_tasks_excluded": meta["heldout_tasks"], "n_train_rows": int(len(tr)),
                "pool_rows_by_predicate": {k: int(v) for k, v in df[fitm].groupby("predicate").size().items()},
                "pool_tasks_by_predicate": {k: sorted(int(t) for t in g.task_id.unique()) for k, g in df[fitm].groupby("predicate")},
                "encoder": meta["encoder"], "determinism": det, "threads": a.threads, "fit_seconds": time.time() - t0,
                "pos_weight": info["pos_weight"], "epoch_train_loss": info["epoch_train_loss"], "sources": meta["sources"]}, out)
    print("saved", out, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--config-id", default=None, help="default: v3_joint selection.json selected")
    main(ap.parse_args())
