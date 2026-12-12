"""finetune_v2 (B): final refit of the finetune/ selected model on ALL non-held-out open_v2 plan rows, and a FLAG-GATED held-out scorer.

Reuses the EXACT code the finetune/ CV runs used (snapshot finetune/runs/main/code/6fb65ec2b2bb, imported read-only) and the
finetune/ plan + crop cache (read-only). Nothing in finetune/ is written. See DESIGN.md section B.

  head      CPU. LP-FT head init = frozen A_mlp256_do0.5_wd0.01_ep20 fitted on all 62,037 plan rows (as b1, no fold held out),
            and the frozen comparator b2all = same head on ALL usable pool rows (as b2). -> refit/baseline/fold-1/
  train     GPU. finetune/ft.py cmd_train with fold=-1 (no test rows: trains on all plan rows) and EPOCHS=1 (the selected epoch),
            config last4_lr1e-5. -> refit/runs/last4_lr1e-5/fold-1/ckpt.pt (final model state) + DONE.json
  smoke     GPU. finetune/ft.py smoke on the refit data, warm-up-aware (gates train).
  heldout   GPU. Scores the held-out OPEN tasks ONCE. Refuses unless --i-confirm-heldout is given. Thresholds are fixed beforehand
            from finetune/results/main_v2/results.json (pooled OOF of the CV runs; never from held-out data).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FT = HERE.parent / "finetune"
SNAP = FT / "runs" / "main" / "code" / "6fb65ec2b2bb"
os.environ["FT_EXP"] = str(FT)                       # ftlib.EXP -> finetune/ (plan/, cache/ read-only)
sys.path.insert(0, str(SNAP))
import ftlib as F  # noqa: E402
import ft as FTM  # noqa: E402

REFIT = HERE / "refit"
CFG = "last4_lr1e-5"
SEL = "last4_lr1e-5_ep1"
CV_RESULTS = FT / "results" / "main_v2" / "results.json"
HELDOUT_OUT = HERE / "results" / "heldout"
assert F.EXP == FT, (F.EXP, FT)


def thresholds():
    r = json.loads(CV_RESULTS.read_text())
    assert r["selected"] == SEL, f"finetune selection changed: {r['selected']}"
    return {"finetune": float(r["models"][SEL]["threshold"]), "b2all": float(r["models"]["b2"]["threshold"]),
            "elapsed_time_norm": float(r["models"]["elapsed_time_norm"]["threshold"]),
            "source": str(CV_RESULTS), "rule": "pooled-OOF argmax balanced accuracy of the 4-fold CV runs (finetune/DESIGN.md)"}


# ----------------------------------------------------------------------------------------------------------- head
def cmd_head(a):
    import torch

    import loto_v3 as L
    from common import set_determinism

    out = REFIT / "baseline" / "fold-1"
    if (out / "DONE.json").exists():
        F.log("refit heads already done:", out); return
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(a.threads)
    set_determinism(F.SEED, "strict")
    df, X, meta, _ = F.load_table(need_inputs=True)
    pm, sub = FTM.checked_plan(df)
    assert not set(sub.task_id.astype(int)) & set(meta["heldout_tasks"]), "held-out task in the plan"
    cfg = next(c for c in L.all_configs() if c["id"] == F.BASELINE_CFG_ID)
    if a.test_epochs:
        assert "verify" in str(a.tag), "test hooks only with --tag verify*"
        cfg = dict(cfg, epochs=a.test_epochs)
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    usable = (df.pool & df.usable).to_numpy()
    tr_all = np.flatnonzero(usable)
    tr_sub = np.sort(sub.row.to_numpy())
    assert usable[tr_sub].all()
    if a.test_max_rows:
        tr_all = tr_all[:: max(1, len(tr_all) // a.test_max_rows)]; tr_sub = tr_sub[:: max(1, len(tr_sub) // a.test_max_rows)]
    dummy = torch.from_numpy(tr_sub[:1])
    info = {"config": cfg, "n_train_subset": int(len(tr_sub)), "n_train_all": int(len(tr_all)), "heldout_tasks_excluded": meta["heldout_tasks"]}
    for name, tr in (("b1", tr_sub), ("b2all", tr_all)):
        t0 = time.time()
        F.log(f"refit {name}: fitting {cfg['id']} on {len(tr)} rows")
        _lg, model, fi = L.fit_predict(cfg, X["A"], y, torch.from_numpy(tr), dummy)
        torch.save({k: v.clone() for k, v in model.state_dict().items()}, out / f"{name}_head.pt")
        info[name] = {"seconds": time.time() - t0, "pos_weight": fi["pos_weight"], "train_rows": fi["train_rows"],
                      "epoch_train_loss": fi["epoch_train_loss"]}
    F.atomic_write_json(out / "DONE.json", info)
    F.log("refit heads DONE", out)


# ---------------------------------------------------------------------------------------------------------- train
def cmd_train(a):
    F.EPOCHS = 1                                     # the selected candidate is epoch 1 of last4_lr1e-5
    a.config, a.fold = CFG, -1                       # fold -1: no plan row has fold -1 -> train on all plan rows, no test rows
    a.cache = str(FT / "cache")
    a.baseline = str(REFIT / "baseline")
    a.runs = a.runs_override or str(REFIT / "runs")   # override only for CPU verification (verify/...)
    if a.runs_override:
        assert "verify" in a.runs_override, "--runs-override is a test hook (must be under verify/)"
    FTM.cmd_train(a)


def cmd_smoke(a):
    """finetune/ft.py cmd_smoke on the refit data (fold -1 head init), with a warm-up-aware optimiser: the snapshot's smoke has no
    LR warm-up, so AdamW is wrapped (this process only) to apply the same linear warm-up as training (100 steps)."""
    import torch

    base = torch.optim.AdamW

    class WarmAdamW(base):
        def __init__(self, groups, **kw):
            super().__init__(groups, **kw)
            self._base_lr = [g["lr"] for g in self.param_groups]
            self._n = 0

        def step(self, *args, **kw):
            self._n += 1
            for g, b in zip(self.param_groups, self._base_lr):
                g["lr"] = b * min(1.0, self._n / F.FT_FIXED["warmup_steps"])
            return super().step(*args, **kw)

    torch.optim.AdamW = WarmAdamW
    a.config, a.fold = CFG, -1
    a.cache = str(FT / "cache")
    a.baseline = str(REFIT / "baseline")
    FTM.cmd_smoke(a)


# -------------------------------------------------------------------------------------------------------- heldout
def heldout_rows(df, k=F.STRIDE):
    """Held-out-task OPEN rows, same rules as the plan: usable, every k-th distinct sampled frame per (task, episode)."""
    ho = df[(df.split == "test_heldout_task")]
    rank = ho.groupby(["task_id", "episode_id"]).decode_frame.rank(method="dense").astype(int) - 1
    keep = ho.index[(rank % k == 0).to_numpy()]
    return df.loc[keep][df.loc[keep].usable].copy()


def cmd_heldout(a):
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor
    from torch.nn import functional as Fn

    from build_cache import to_u8
    from common import auroc, balanced_accuracy, decode_frames
    from evaluate import fit_binned

    if not a.i_confirm_heldout:
        raise SystemExit("held-out scoring is a one-time evaluation: rerun with --i-confirm-heldout only after the owner's decision")
    if HELDOUT_OUT.exists() and any(HELDOUT_OUT.iterdir()) and not (HELDOUT_OUT / "IN_PROGRESS").exists():
        raise SystemExit(f"{HELDOUT_OUT} exists: the held-out evaluation was already run; refusing to run it again")
    ck = REFIT / "runs" / CFG / "fold-1" / "ckpt.pt"
    if not (REFIT / "runs" / CFG / "fold-1" / "DONE.json").exists():
        raise SystemExit("refit model not finished (refit/runs/.../DONE.json missing)")
    HELDOUT_OUT.mkdir(parents=True, exist_ok=True)
    (HELDOUT_OUT / "IN_PROGRESS").write_text(time.strftime("%F %T"))
    thr = thresholds()
    F.atomic_write_json(HELDOUT_OUT / "thresholds_fixed_before_scoring.json", thr)
    df, X, meta, ex = F.load_table(need_inputs=True)
    h = heldout_rows(df)
    assert set(h.task_id.astype(int)) <= set(meta["heldout_tasks"]) and len(h), "no held-out rows"
    F.log(f"held-out rows {len(h)} tasks {sorted(h.task_id.unique())} frames {h.groupby(['video_path', 'decode_frame']).ngroups}")
    # crops (decode once, uint8 as the cache) -> memmap in the output dir
    enc = json.loads((F.V2 / "encoder" / "ENCODER.json").read_text())
    proc = AutoImageProcessor.from_pretrained(enc["snapshot_path"], local_files_only=True, use_fast=False)
    mmp = HELDOUT_OUT / "crops_u8.npy"
    mm = np.lib.format.open_memmap(mmp, mode="w+", dtype=np.uint8, shape=(len(h), 3, F.IMG, F.IMG))
    h = h.reset_index().rename(columns={"index": "row"})
    for video, g in h.groupby("video_path", sort=True):
        frames = sorted(int(f) for f in g.decode_frame.unique())
        byf = {f: gg for f, gg in g.groupby("decode_frame")}
        for idx, rgb in decode_frames(video, frames):
            for i, r in byf[idx].iterrows():
                mm[i] = to_u8(proc, Image.fromarray(rgb[int(r.crop_y0):int(r.crop_y1), int(r.crop_x0):int(r.crop_x1)]))
    mm.flush(); del mm
    dev = a.device
    txt_n = Fn.normalize(ex["txt_emb"], dim=-1)
    txt = txt_n[ex["query_index"][h.row.to_numpy()]]
    y = h.label.to_numpy().astype(int)
    ds = FTM.CropDS(mmp, np.arange(len(h)), txt, torch.tensor(y, dtype=torch.float32))
    m = FTM.FTModel(dev, F.FT_CONFIGS[CFG]["blocks"], None, amp=(a.amp == "on"))
    m.load_state(torch.load(ck, map_location="cpu", weights_only=False)["model"])
    s_ft = FTM.predict(m, ds, np.arange(len(h)), a.eval_batch, a.workers, dev.startswith("cuda"))
    # frozen comparator b2all on the cached frozen features (same rows)
    from train import make_head
    hd = make_head("mlp", X["A"].shape[1], F.FT_FIXED["head"])
    hd.load_state_dict(torch.load(REFIT / "baseline" / "fold-1" / "b2all_head.pt", map_location="cpu")); hd.eval()
    with torch.no_grad():
        s_b2 = hd(X["A"][torch.from_numpy(h.row.to_numpy())]).flatten().numpy()
    full = df[df.pool & df.usable & (df.role == "target")]
    lookup, _ = fit_binned(full.t_norm.to_numpy(), full.label.to_numpy())
    s_el = lookup(h.t_norm.to_numpy())
    res = {}
    for name, s, t in (("finetune", s_ft, thr["finetune"]), ("b2all", s_b2, thr["b2all"]), ("elapsed_time_norm", s_el, thr["elapsed_time_norm"])):
        per = {}
        for task in sorted(h.task_id.unique()):
            mk = (h.task_id == task).to_numpy()
            per[int(task)] = {"bacc": balanced_accuracy(y[mk], s[mk] >= t), "auroc": auroc(y[mk], s[mk]), "n": int(mk.sum()), "n_pos": int(y[mk].sum())}
        res[name] = {"threshold": t, "per_task": per, "mean_task_bacc": float(np.mean([v["bacc"] for v in per.values()])),
                     "mean_task_auroc": float(np.mean([v["auroc"] for v in per.values()])),
                     "pooled_bacc": balanced_accuracy(y, s >= t), "pooled_auroc": auroc(y, s)}
        np.save(HELDOUT_OUT / f"{name}_scores.npy", np.asarray(s, np.float32))
    h[["sample_id", "row", "task_id", "episode_id", "label"]].to_parquet(HELDOUT_OUT / "rows.parquet")
    R = {"heldout_tasks": meta["heldout_tasks"], "n_rows": int(len(h)), "thresholds": thr, "results": res,
         "model": str(ck), "finished": time.strftime("%F %T"), "slurm_job_id": os.environ.get("SLURM_JOB_ID")}
    F.atomic_write_json(HELDOUT_OUT / "results.json", R)
    L_ = ["# finetune_v2 (B): ONE-TIME held-out evaluation, OPEN, open_v2 held-out tasks", "",
          f"Rows {len(h)} (usable, every {F.STRIDE}th distinct frame). Thresholds fixed before scoring from {CV_RESULTS.name} (pooled OOF of the CV runs).", "",
          "| model | threshold | mean task bacc | mean task AUROC | pooled bacc | per task bacc |", "|---|---|---|---|---|---|"]
    for n, r in res.items():
        pt = ", ".join(f"{t}: {v['bacc']:.3f}" for t, v in r["per_task"].items())
        L_.append(f"| {n} | {r['threshold']:.3f} | {r['mean_task_bacc']:.4f} | {r['mean_task_auroc']:.4f} | {r['pooled_bacc']:.4f} | {pt} |")
    (HELDOUT_OUT / "RESULTS.md").write_text("\n".join(L_) + "\n")
    (HELDOUT_OUT / "IN_PROGRESS").unlink()
    (HERE / "HELDOUT_USED").write_text(f"held-out evaluation run {time.strftime('%F %T')} job {os.environ.get('SLURM_JOB_ID')}\n")
    F.log("held-out DONE", HELDOUT_OUT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("head"); p.add_argument("--threads", type=int, default=3)
    p.add_argument("--test-epochs", type=int, default=0); p.add_argument("--test-max-rows", type=int, default=0); p.add_argument("--tag", default="")
    p.set_defaults(f=cmd_head)
    p = sp.add_parser("train")
    p.add_argument("--device", default="cuda"); p.add_argument("--amp", default="auto", choices=["auto", "on", "off"])
    p.add_argument("--batch", type=int, default=F.FT_FIXED["batch_size"]); p.add_argument("--eval-batch", type=int, default=64)
    p.add_argument("--workers", type=int, default=4); p.add_argument("--ckpt-every", type=int, default=400)
    p.add_argument("--log-every", type=int, default=50); p.add_argument("--max-steps", type=int, default=0, help="test hook")
    p.add_argument("--runs-override", default="", help="test hook: write the run under verify/")
    p.set_defaults(f=cmd_train)
    p = sp.add_parser("smoke"); p.add_argument("--out", required=True); p.add_argument("--steps", type=int, default=30)
    p.add_argument("--device", default="cuda"); p.add_argument("--amp", default="auto", choices=["auto", "on", "off"])
    p.add_argument("--batch", type=int, default=F.FT_FIXED["batch_size"]); p.add_argument("--eval-batch", type=int, default=64)
    p.add_argument("--workers", type=int, default=4); p.add_argument("--check-rows", type=int, default=16); p.add_argument("--eval-rows", type=int, default=512)
    p.add_argument("--cos-tol-fp32", type=float, default=0.9999); p.add_argument("--cos-tol-amp", type=float, default=0.995)
    p.add_argument("--max-reserved-gib", type=float, default=14.0)
    p.set_defaults(f=cmd_smoke)
    p = sp.add_parser("heldout"); p.add_argument("--i-confirm-heldout", action="store_true")
    p.add_argument("--device", default="cuda"); p.add_argument("--amp", default="on", choices=["on", "off"])
    p.add_argument("--eval-batch", type=int, default=64); p.add_argument("--workers", type=int, default=4)
    p.set_defaults(f=cmd_heldout)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
