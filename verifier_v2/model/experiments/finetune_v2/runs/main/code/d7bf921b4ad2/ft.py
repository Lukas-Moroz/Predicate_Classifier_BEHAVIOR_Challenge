"""finetune_v2 (A): copy of finetune/ft.py for open_hard, 5-fold leave-one-task-out (DESIGN.md). Changes vs finetune/ft.py are
marked "# v2:": (1) smoke applies the same linear LR warm-up as train (warm-up-aware guard), (2) report adds strict thresholds
(threshold of fold k chosen on the OOF logits of the other folds) and uses them as the primary score. Subcommands:

  plan      CPU. Writes plan/{PLAN.json,folds.json,subset.parquet} (deterministic; refuses to overwrite a different plan).
  baseline  CPU. --fold k. Frozen v3_joint winner on cached features: b1 (subset training rows), b2 (all training rows).
  smoke     GPU (or CPU for tests). Environment, preprocessing identity, step-0 reproduction of the cached embeddings, one real
            optimisation step, memory + throughput. Writes smoke_passed.json.
  train     GPU. --config ID --fold k. Resumable fine-tune; logits for epochs 0..3 on the fold's test rows.
  report    CPU. Pooled-OOF threshold, per-task/fold scores, selection, decision rules -> results/<name>/.
"""
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import ftlib as F


# ------------------------------------------------------------------------------------------------------------ plan
def cmd_plan(a):
    df, _, meta, _ = F.load_table()
    folds, sub = F.build_plan(df)
    d = F.plan_dir()
    ids = "\n".join(sub.sample_id)
    pm = {"feat_tag": F.FEAT_TAG, "samples_sha256": meta["sources"][0]["samples_sha256"],
          "features_sha256": meta["sources"][0]["features_sha256"], "stride": F.STRIDE, "n_folds": F.N_FOLDS,
          "folds": {str(k): v for k, v in sorted(folds.items())}, "heldout_tasks": meta["heldout_tasks"],
          "n_subset_rows": int(len(sub)), "n_subset_frames": int(sub.groupby(["video_path", "decode_frame"]).ngroups),
          "n_videos": int(sub.video_path.nunique()), "subset_sha256": F.sha256_bytes(ids.encode()),
          "rows_per_fold_test": {str(k): int((sub.fold == k).sum()) for k in range(F.N_FOLDS)},
          "tasks_per_fold": {str(k): sorted(int(t) for t in sub[sub.fold == k].task_id.unique()) for k in range(F.N_FOLDS)},
          "usable_pool_rows_all": int((df.pool & df.usable).sum()), "label_rate_subset": float(sub.label.mean())}
    if (d / "PLAN.json").exists():
        old = json.loads((d / "PLAN.json").read_text())
        if old != json.loads(json.dumps(pm)):
            raise SystemExit(f"{d}/PLAN.json exists and differs from the recomputed plan; refusing to overwrite")
        F.log("plan identical to the existing one:", d)
        return
    d.mkdir(parents=True, exist_ok=True)
    sub.to_parquet(d / "subset.parquet")
    F.atomic_write_json(d / "folds.json", pm["folds"])
    F.atomic_write_json(d / "PLAN.json", pm)
    F.log(json.dumps({k: pm[k] for k in ("n_subset_rows", "n_subset_frames", "n_videos", "rows_per_fold_test", "tasks_per_fold")}))


def checked_plan(df):
    pm, sub = F.load_plan()
    folds = F.assign_folds(df)
    assert {str(k): v for k, v in sorted(folds.items())} == pm["folds"], "folds differ from plan"
    assert F.sha256_bytes("\n".join(sub.sample_id).encode()) == pm["subset_sha256"], "subset differs from PLAN.json"
    assert (df.loc[sub.row, "sample_id"].to_numpy() == sub.sample_id.to_numpy()).all(), "plan rows do not match the table"
    return pm, sub


# -------------------------------------------------------------------------------------------------------- baseline
def cmd_baseline(a):
    import torch

    import loto_v3 as L
    from common import set_determinism

    k = a.fold
    out = Path(a.out) / f"fold{k}"
    if (out / "DONE.json").exists():
        F.log("baseline fold", k, "already done:", out)
        return
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(a.threads)
    set_determinism(F.SEED, "strict")
    df, X, meta, _ = F.load_table(need_inputs=True)
    pm, sub = checked_plan(df)
    cfg = next(c for c in L.all_configs() if c["id"] == F.BASELINE_CFG_ID)
    A = X["A"]
    y = torch.tensor(df.label.clip(lower=0).to_numpy())
    tfold = df.task_id.map({int(t): f for t, f in pm["folds"].items()}).fillna(-1).astype(int).to_numpy()
    usable = (df.pool & df.usable).to_numpy()
    te = np.flatnonzero(usable & (tfold == k))
    tr_all = np.flatnonzero(usable & (tfold >= 0) & (tfold != k))
    in_sub = np.zeros(len(df), bool)
    in_sub[sub.row.to_numpy()] = True
    tr_sub = tr_all[in_sub[tr_all]]
    if a.test_epochs or a.test_max_rows:      # CPU-verification hooks ONLY (output goes to verify/, never to runs/)
        assert "verify" in str(out), "test hooks are only allowed with --out under verify/"
        if a.test_epochs:
            cfg = dict(cfg, epochs=a.test_epochs)
        if a.test_max_rows:
            tr_all = tr_all[:: max(1, len(tr_all) // a.test_max_rows)]
            tr_sub = tr_sub[:: max(1, len(tr_sub) // a.test_max_rows)]
            te = te[:: max(1, len(te) // a.test_max_rows)]
    info = {"fold": k, "config": cfg, "threads": a.threads, "n_test_all": int(len(te)), "n_train_all": int(len(tr_all)),
            "n_train_subset": int(len(tr_sub)), "samples_sha256": pm["samples_sha256"], "subset_sha256": pm["subset_sha256"]}
    np.save(out / "test_rows.npy", te)
    for name, tr in (("b1", tr_sub), ("b2", tr_all)):   # b1 first: it is the fine-tune's head init
        if (out / f"{name}_logits.npy").exists():
            continue
        t0 = time.time()
        F.log(f"fold {k} {name}: fitting {cfg['id']} on {len(tr)} rows, predicting {len(te)}")
        logits, model, fi = L.fit_predict(cfg, A, y, torch.from_numpy(tr), torch.from_numpy(te))
        torch.save({k_: v.clone() for k_, v in model.state_dict().items()}, out / f"{name}_head.pt")
        np.save(out / f"{name}_logits.npy", logits)
        info[name] = {"seconds": time.time() - t0, "pos_weight": fi["pos_weight"], "train_rows": fi["train_rows"],
                      "train_pos": fi["train_pos"], "epoch_train_loss": fi["epoch_train_loss"]}
        F.log(f"fold {k} {name} done in {time.time() - t0:.0f}s, final train loss {fi['epoch_train_loss'][-1]:.4f}")
    F.atomic_write_json(out / "DONE.json", info)


# ----------------------------------------------------------------------------------------------------- the model
class FTModel:
    """SigLIP vision tower with the last `blocks` layers + post-LN + pool head trainable, plus the input-A MLP head."""

    def __init__(self, device, blocks, head_state=None, amp=True):
        import torch
        from torch import nn

        from common import load_encoder
        from train import make_head

        model, proc, _tok, ident = load_encoder(None, False, device)
        self.ident, self.rescale = ident, float(proc.rescale_factor)
        self.vm = model.vision_model
        del model.text_model
        self.device, self.amp = device, bool(amp)
        self.vm.eval()
        for p in self.vm.parameters():
            p.requires_grad_(False)
        self.n_frozen = len(self.vm.encoder.layers) - blocks
        train_mods = list(self.vm.encoder.layers[self.n_frozen:]) + [self.vm.post_layernorm, self.vm.head]
        for m in train_mods:
            for p in m.parameters():
                p.requires_grad_(True)
        self.backbone_params = [p for m in train_mods for p in m.parameters()]
        self.head = make_head("mlp", 3 * self.vm.config.hidden_size, F.FT_FIXED["head"]).to(device)
        if head_state is not None:
            self.head.load_state_dict(head_state)
        self.trainable_names = [n for n, p in self.vm.named_parameters() if p.requires_grad]
        self.n_backbone = sum(p.numel() for p in self.backbone_params)
        self.n_vision = sum(p.numel() for p in self.vm.parameters())
        self._nn = nn

    def autocast(self):
        import torch

        return torch.autocast(device_type="cuda" if self.device.startswith("cuda") else "cpu", dtype=torch.float16,
                              enabled=self.amp and self.device.startswith("cuda"))

    def pixels(self, u8):
        x = u8.to(self.device, non_blocking=True).float() * self.rescale
        return (x - 0.5) / 0.5

    def embed(self, u8):
        """Image embedding as get_image_features (pooler_output); frozen prefix under no_grad."""
        import torch

        pix = self.pixels(u8)
        with self.autocast():
            with torch.no_grad():
                h = self.vm.embeddings(pix)
                for layer in self.vm.encoder.layers[:self.n_frozen]:
                    h = layer(h, None)[0]
            for layer in self.vm.encoder.layers[self.n_frozen:]:
                h = layer(h, None)[0]
            h = self.vm.post_layernorm(h)
            e = self.vm.head(h)
        return e.float()

    def logits(self, u8, txt):
        import torch
        from torch.nn import functional as Fn

        i = Fn.normalize(self.embed(u8), dim=-1)
        t = txt.to(self.device, non_blocking=True)
        return self.head(torch.cat([i, t, i * t], 1)).flatten().float()

    def state(self):
        sd = self.vm.state_dict()
        return {"vm": {n: sd[n].detach().cpu() for n in self.trainable_names}, "head": {k: v.cpu() for k, v in self.head.state_dict().items()}}

    def load_state(self, st):
        sd = self.vm.state_dict()
        for n, v in st["vm"].items():
            sd[n].copy_(v)
        self.head.load_state_dict(st["head"])


class CropDS:
    def __init__(self, mm_path, cache_rows, txt, y):
        self.p, self.rows, self.txt, self.y, self.mm = str(mm_path), np.asarray(cache_rows), txt, y, None

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        import torch

        if self.mm is None:
            self.mm = np.load(self.p, mmap_mode="r")
        return torch.from_numpy(np.array(self.mm[self.rows[i]])), self.txt[i], self.y[i]


def make_loader(ds, batches, workers, pin):
    import torch

    # dedicated generator: DataLoader draws its worker base_seed from it, NOT from the global RNG that drives dropout, so the
    # dropout stream does not depend on the number of workers or on how many iterators a resumed run creates.
    kw = dict(batch_sampler=[list(map(int, b)) for b in batches], num_workers=workers, pin_memory=pin,
              generator=torch.Generator().manual_seed(F.SEED))
    if workers > 0:
        kw.update(prefetch_factor=4, multiprocessing_context="fork", persistent_workers=False)
    return torch.utils.data.DataLoader(ds, **kw)


def load_run_data(a, df, ex, pm, sub, fold=None):
    """Plan rows that are in the cache, with per-row text embedding and label. Returns dict."""
    import torch
    from torch.nn import functional as Fn

    cdir = Path(a.cache)
    done = json.loads((cdir / "DONE.json").read_text())
    idx = pd.read_parquet(cdir / "index.parquet").set_index("sample_id").cache_row
    keep = sub.sample_id.isin(idx.index).to_numpy()
    if not keep.all() and done["definition"]["max_rows"] == 0:
        raise SystemExit(f"cache {cdir} lacks {int((~keep).sum())} plan rows")
    s = sub[keep].reset_index(drop=True)
    txt_n = Fn.normalize(ex["txt_emb"], dim=-1)
    txt = txt_n[ex["query_index"][s.row.to_numpy()]]
    return {"sub": s, "cache_rows": idx.loc[s.sample_id].to_numpy(), "txt": txt, "y": torch.tensor(s.label.to_numpy(), dtype=torch.float32),
            "mm": cdir / "crops_u8.npy", "cache_def": done["definition"]}


def resolve_amp(a, device):
    return {"on": True, "off": False, "auto": device.startswith("cuda")}[a.amp]


def predict(m, ds, idx, batch, workers, pin):
    import torch

    m.head.eval()
    batches = [idx[i:i + batch] for i in range(0, len(idx), batch)]
    out = []
    with torch.no_grad():
        for u8, txt, _ in make_loader(ds, batches, workers, pin):
            out.append(m.logits(u8, txt).cpu())
    return torch.cat(out).numpy() if out else np.zeros(0, np.float32)


# ------------------------------------------------------------------------------------------------------- smoke
def cmd_smoke(a):
    import torch
    from torch.nn import functional as Fn

    from common import runtime_info, set_determinism

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rep = {"device": a.device, "runtime": runtime_info(), "checks": {}}
    dev = a.device
    if dev.startswith("cuda"):
        assert torch.cuda.is_available(), "CUDA not available (check --nv, APPTAINER_BIND unset, CUDA_VISIBLE_DEVICES)"
        rep["gpu"] = {"name": torch.cuda.get_device_name(0), "capability": torch.cuda.get_device_capability(0),
                      "total_gib": torch.cuda.get_device_properties(0).total_memory / 2**30}
        x = torch.randn(256, 256, device=dev)
        assert torch.isfinite(x @ x).all()
        F.log("CUDA OK:", rep["gpu"])
    set_determinism(F.SEED, "warn")
    df, _, meta, ex = F.load_table()
    pm, sub = checked_plan(df)
    d = load_run_data(a, df, ex, pm, sub)
    s, B = d["sub"], a.batch
    ds = CropDS(d["mm"], d["cache_rows"], d["txt"], d["y"])
    cfg = F.FT_CONFIGS[a.config]
    # head init from the fold's b1 head if available (real run) else a fresh head (tests)
    hp = Path(a.baseline) / f"fold{a.fold}" / "b1_head.pt"
    head_state = None
    if hp.exists():
        head_state = torch.load(hp, map_location="cpu")
    amp = resolve_amp(a, dev)
    m = FTModel(dev, cfg["blocks"], head_state, amp=amp)
    rep["trainable"] = {"backbone_params": m.n_backbone, "vision_params": m.n_vision, "n_frozen_layers": m.n_frozen,
                        "head_init_from_baseline": head_state is not None}
    F.log("trainable backbone params", m.n_backbone, "of", m.n_vision)

    # 1) step-0 identity: untouched tower reproduces the cached embeddings (fp32 first, then the run precision)
    n_chk = min(a.check_rows, len(s))
    pick = np.linspace(0, len(s) - 1, n_chk).astype(int)
    u8 = torch.stack([ds[int(i)][0] for i in pick])
    ref = ex["img_emb"][s.row.to_numpy()[pick]]
    with torch.no_grad():
        for tag, amp_on in (("fp32", False), ("run_precision", amp)):
            m.amp = amp_on
            e = m.embed(u8).cpu()
            cos = Fn.cosine_similarity(e, ref, dim=-1)
            rep["checks"][f"step0_cosine_{tag}"] = {"min": float(cos.min()), "mean": float(cos.mean()),
                                                    "max_abs_diff": float((e - ref).abs().max())}
            F.log(f"step-0 cosine vs cached features ({tag}): min {float(cos.min()):.6f}")
        m.amp = amp
    tol = a.cos_tol_fp32
    assert rep["checks"]["step0_cosine_fp32"]["min"] >= tol, f"untouched tower does not reproduce cached embeddings (min cos < {tol})"
    assert rep["checks"]["step0_cosine_run_precision"]["min"] >= a.cos_tol_amp, "fp16 autocast distorts embeddings"
    # head init consistency: logits of the untouched model vs the stored b1 logits are not comparable row-wise (different rows); skip.

    # 2) real optimisation steps at the run batch size: finiteness, only trainables move, memory, throughput
    from train import make_opt  # noqa: F401  (same AdamW settings family)
    groups = [{"params": m.backbone_params, "lr": cfg["lr_backbone"]}, {"params": list(m.head.parameters()), "lr": cfg["lr_head"]}]
    opt = torch.optim.AdamW(groups, weight_decay=F.FT_FIXED["weight_decay"], foreach=False, fused=False)
    scaler = torch.amp.GradScaler("cuda", enabled=amp and dev.startswith("cuda"))
    frozen_w = m.vm.embeddings.patch_embedding.weight.detach().clone()
    frozen_l0 = m.vm.encoder.layers[0].mlp.fc1.weight.detach().clone()
    tr_w = m.vm.encoder.layers[-1].mlp.fc1.weight.detach().clone()
    g = torch.Generator().manual_seed(0)
    order = torch.randperm(len(s), generator=g)
    n_pos = float(d["y"].sum()); pw = torch.tensor((len(s) - n_pos) / max(n_pos, 1.0)).to(dev)
    if dev.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats()
    m.head.train()
    times, losses, n_nonfinite_gn = [], [], 0
    steps = a.steps
    base_lr = [g_["lr"] for g_ in opt.param_groups]                         # v2: warm-up-aware smoke (same schedule as train)
    for st in range(steps):
        for g_, b_ in zip(opt.param_groups, base_lr):                        # v2
            g_["lr"] = b_ * min(1.0, (st + 1) / F.FT_FIXED["warmup_steps"])  # v2
        idx = order[(st * B) % max(1, len(s) - B):][:B]
        batch = [ds[int(i)] for i in idx]
        u8 = torch.stack([b[0] for b in batch]); txt = torch.stack([b[1] for b in batch]); y = torch.stack([b[2] for b in batch]).to(dev)
        if dev.startswith("cuda"):
            torch.cuda.synchronize()
        t0 = time.time()
        opt.zero_grad(set_to_none=True)
        loss = Fn.binary_cross_entropy_with_logits(m.logits(u8, txt), y, pos_weight=pw)
        scaler.scale(loss).backward()
        scaler.unscale_(opt)
        gn = torch.nn.utils.clip_grad_norm_(m.backbone_params + list(m.head.parameters()), F.FT_FIXED["grad_clip"])
        scaler.step(opt); scaler.update()
        if dev.startswith("cuda"):
            torch.cuda.synchronize()
        times.append(time.time() - t0); losses.append(float(loss))
        assert math.isfinite(losses[-1]), f"non-finite loss at step {st}"
        n_nonfinite_gn += int(not math.isfinite(float(gn)))   # fp16 GradScaler skips overflowing steps in the first few iterations: expected
        F.log(f"smoke step {st} loss {losses[-1]:.4f} gradnorm {float(gn):.3f} {B / times[-1]:.1f} img/s")
    assert torch.equal(frozen_w, m.vm.embeddings.patch_embedding.weight) and torch.equal(frozen_l0, m.vm.encoder.layers[0].mlp.fc1.weight), \
        "a frozen weight changed"
    assert not torch.equal(tr_w, m.vm.encoder.layers[-1].mlp.fc1.weight), "a trainable weight did not change"
    assert m.vm.encoder.layers[0].mlp.fc1.weight.grad is None, "a frozen layer received a gradient"
    assert n_nonfinite_gn <= steps // 2, f"{n_nonfinite_gn}/{steps} steps had non-finite gradients"
    warm = times[min(2, len(times) - 1):]
    rep["train"] = {"batch": B, "steps": steps, "img_per_s_median": float(B / np.median(warm)), "losses": losses,
                    "amp": amp, "steps_with_nonfinite_grad": n_nonfinite_gn}
    if dev.startswith("cuda"):
        rep["train"]["max_allocated_gib"] = torch.cuda.max_memory_allocated() / 2**30
        rep["train"]["max_reserved_gib"] = torch.cuda.max_memory_reserved() / 2**30
        assert rep["train"]["max_reserved_gib"] < a.max_reserved_gib, \
            f"reserved {rep['train']['max_reserved_gib']:.1f} GiB >= {a.max_reserved_gib}: rerun with a smaller --batch"
    # 3) eval throughput
    t0 = time.time(); ne = min(a.eval_rows, len(s))
    lg = predict(m, ds, np.arange(ne), a.eval_batch, a.workers, dev.startswith("cuda"))
    assert np.isfinite(lg).all()
    rep["eval"] = {"rows": int(ne), "img_per_s": ne / (time.time() - t0), "batch": a.eval_batch}
    if dev.startswith("cuda"):
        rep["eval"]["max_reserved_gib_after_eval"] = torch.cuda.max_memory_reserved() / 2**30
    rep["cache_definition"] = d["cache_def"]
    rep["passed"] = time.strftime("%F %T")
    F.atomic_write_json(out / "smoke_passed.json", rep)
    F.log("SMOKE PASSED", json.dumps({k: rep[k] for k in ("train", "eval")}, default=str)[:600])


# -------------------------------------------------------------------------------------------------------- train
def save_ckpt(path, m, opt, scaler, state):
    import torch

    tmp = Path(str(path) + ".tmp")
    torch.save({"model": m.state(), "opt": opt.state_dict(), "scaler": scaler.state_dict(), "state": state,
                "rng_cpu": torch.get_rng_state(),
                "rng_cuda": torch.cuda.get_rng_state() if torch.cuda.is_available() else None}, tmp)
    os.replace(tmp, path)


def cmd_train(a):
    import torch
    from torch.nn import functional as Fn

    from common import set_determinism

    cfg_id, k = a.config, a.fold
    cfg = F.FT_CONFIGS[cfg_id]
    out = Path(a.runs) / cfg_id / f"fold{k}"
    if (out / "DONE.json").exists():
        F.log("already done:", out)
        return
    out.mkdir(parents=True, exist_ok=True)
    set_determinism(F.SEED, "warn")
    dev = a.device
    amp = resolve_amp(a, dev)
    df, _, meta, ex = F.load_table()
    pm, sub = checked_plan(df)
    d = load_run_data(a, df, ex, pm, sub)
    s = d["sub"]
    tr = np.flatnonzero((s.fold != k).to_numpy()); te = np.flatnonzero((s.fold == k).to_numpy())
    bh = Path(a.baseline) / f"fold{k}" / "b1_head.pt"
    if not bh.exists():
        raise SystemExit(f"missing LP-FT head init {bh} (run the baseline stage first)")
    definition = {"config_id": cfg_id, "config": cfg, "fixed": F.FT_FIXED, "epochs": F.EPOCHS, "fold": k, "amp": amp,
                  "batch": a.batch, "subset_sha256": pm["subset_sha256"],
                  "cache_definition": d["cache_def"], "code_sha256": F.code_sha(), "n_train": int(len(tr)), "n_test": int(len(te)),
                  "head_init_sha256": F.sha256_bytes(bh.read_bytes())}
    dpath = out / "definition.json"
    if dpath.exists():
        if json.loads(dpath.read_text()) != json.loads(json.dumps(definition, default=F._jd)):
            raise SystemExit(f"{dpath} differs from this invocation (config/code/data changed); refusing to resume or overwrite")
    else:
        F.atomic_write_json(dpath, definition)
    B = definition["batch"]
    ds = CropDS(d["mm"], d["cache_rows"], d["txt"], d["y"])
    m = FTModel(dev, cfg["blocks"], torch.load(bh, map_location="cpu"), amp=amp)
    groups = [{"params": m.backbone_params, "lr": cfg["lr_backbone"]}, {"params": list(m.head.parameters()), "lr": cfg["lr_head"]}]
    base_lr = [g["lr"] for g in groups]
    opt = torch.optim.AdamW(groups, weight_decay=F.FT_FIXED["weight_decay"], foreach=False, fused=False)
    scaler = torch.amp.GradScaler("cuda", enabled=amp and dev.startswith("cuda"))
    ytr = d["y"][tr]
    pos_weight = torch.tensor(float((len(ytr) - ytr.sum()) / ytr.sum())).to(dev)
    state = {"epoch": 0, "step_in_epoch": 0, "global_step": 0, "train_seconds": 0.0, "invocations": 0, "losses": []}
    ck = out / "ckpt.pt"
    resumed = False
    if ck.exists():
        c = torch.load(ck, map_location="cpu", weights_only=False)
        m.load_state(c["model"]); opt.load_state_dict(c["opt"]); scaler.load_state_dict(c["scaler"])
        state = c["state"]
        torch.set_rng_state(c["rng_cpu"])
        if c.get("rng_cuda") is not None and dev.startswith("cuda"):
            torch.cuda.set_rng_state(c["rng_cuda"])
        resumed = True
        F.log(f"RESUMED from {ck}: epoch {state['epoch']} step_in_epoch {state['step_in_epoch']} global {state['global_step']}")
    else:
        torch.manual_seed(F.SEED)
    state["invocations"] += 1
    logf = open(out / "log.jsonl", "a")
    np.save(out / "test_rows.npy", s.row.to_numpy()[te])
    F.log(f"{cfg_id} fold {k}: train {len(tr)} test {len(te)} batch {B} amp {amp} trainable {m.n_backbone / 1e6:.1f}M "
          f"epochs {F.EPOCHS} steps/epoch {math.ceil(len(tr) / B)}")
    pin = dev.startswith("cuda")
    t_inv = time.time()
    last_ck = time.time()
    stats = {"peak_alloc_gib": 0.0}

    def evaluate(ep):
        f = out / f"logits_ep{ep}.npy"
        if f.exists():
            return
        t0 = time.time()
        lg = predict(m, ds, te, a.eval_batch, a.workers, pin)
        assert np.isfinite(lg).all(), "non-finite eval logits"
        np.save(str(f) + ".tmp.npy", lg); os.replace(str(f) + ".tmp.npy", f)
        rec = {"type": "eval", "epoch": ep, "rows": int(len(te)), "seconds": time.time() - t0}
        logf.write(json.dumps(rec) + "\n"); logf.flush()
        F.log(f"eval epoch {ep}: {len(te)} rows in {rec['seconds']:.0f}s -> {f.name}")

    while True:
        evaluate(state["epoch"])
        if state["epoch"] >= F.EPOCHS:
            break
        e = state["epoch"]
        gen = torch.Generator().manual_seed(F.SEED * 1000 + e)
        perm = tr[torch.randperm(len(tr), generator=gen).numpy()]
        batches = [perm[i:i + B] for i in range(0, len(perm), B)]
        start = state["step_in_epoch"]
        loader = make_loader(ds, batches[start:], a.workers, pin)
        m.head.train()
        run_loss, run_n, t_win, n_win = 0.0, 0, time.time(), 0
        for si, (u8, txt, y) in enumerate(loader, start=start):
            gstep = state["global_step"]
            lrf = min(1.0, (gstep + 1) / F.FT_FIXED["warmup_steps"])
            for g_, b_ in zip(opt.param_groups, base_lr):
                g_["lr"] = b_ * lrf
            opt.zero_grad(set_to_none=True)
            loss = Fn.binary_cross_entropy_with_logits(m.logits(u8, txt), y.to(dev, non_blocking=True), pos_weight=pos_weight)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(m.backbone_params + list(m.head.parameters()), F.FT_FIXED["grad_clip"])
            scaler.step(opt); scaler.update()
            lv = float(loss.detach())
            if not math.isfinite(lv):
                raise RuntimeError(f"non-finite loss at global step {gstep}")
            state["global_step"] += 1; state["step_in_epoch"] = si + 1
            run_loss += lv * len(y); run_n += len(y); n_win += len(y)
            if state["global_step"] % a.log_every == 0:
                dt = time.time() - t_win
                rec = {"type": "train", "epoch": e + 1, "step": state["global_step"], "loss": run_loss / run_n, "lr_bb": opt.param_groups[0]["lr"],
                       "scale": float(scaler.get_scale()), "img_per_s": n_win / dt}
                if pin:
                    stats["peak_alloc_gib"] = max(stats["peak_alloc_gib"], torch.cuda.max_memory_allocated() / 2**30)
                    rec["peak_alloc_gib"] = stats["peak_alloc_gib"]
                logf.write(json.dumps(rec) + "\n"); logf.flush()
                state["losses"].append((state["global_step"], rec["loss"]))
                F.log(f"ep {e + 1}/{F.EPOCHS} step {si + 1}/{len(batches)} loss {rec['loss']:.4f} {rec['img_per_s']:.1f} img/s")
                run_loss, run_n, t_win, n_win = 0.0, 0, time.time(), 0
            if state["global_step"] % a.ckpt_every == 0 and si + 1 < len(batches):
                state["train_seconds"] += time.time() - t_inv; t_inv = time.time()
                save_ckpt(ck, m, opt, scaler, state)
            if a.max_steps and state["global_step"] >= a.max_steps:
                state["train_seconds"] += time.time() - t_inv
                save_ckpt(ck, m, opt, scaler, state)
                F.log(f"--max-steps {a.max_steps} reached: checkpoint written, exiting (test hook; run is NOT done)")
                return
        state["epoch"] = e + 1; state["step_in_epoch"] = 0
        state["train_seconds"] += time.time() - t_inv; t_inv = time.time()
        save_ckpt(ck, m, opt, scaler, state)
    done = {"definition_sha256": F.sha256_bytes(json.dumps(definition, sort_keys=True, default=F._jd).encode()), "config_id": cfg_id,
            "fold": k, "global_steps": state["global_step"], "train_seconds_total": state["train_seconds"],
            "invocations": state["invocations"], "resumed_at_least_once": resumed or state["invocations"] > 1,
            "peak_alloc_gib_this_invocation": stats["peak_alloc_gib"], "final_loss_curve": state["losses"][-5:],
            "finished": time.strftime("%F %T"), "slurm_job_id": os.environ.get("SLURM_JOB_ID")}
    F.atomic_write_json(out / "DONE.json", done)
    F.log("DONE", out)


# ------------------------------------------------------------------------------------------------------- report
def _fold_scores(y, s, task, tfold, thr):
    from common import auroc, balanced_accuracy

    per = {}
    for t in sorted(np.unique(task)):
        mk = task == t
        per[int(t)] = {"bacc": balanced_accuracy(y[mk], s[mk] >= thr), "auroc": auroc(y[mk], s[mk]), "n": int(mk.sum()),
                       "n_pos": int(y[mk].sum()), "fold": int(tfold[t])}
    return per


def summarize(y, s, task, tfold):
    from common import best_threshold

    thr, pooled = best_threshold(y, s)
    per = _fold_scores(y, s, task, tfold, thr)
    fold_mean = {f: float(np.mean([v["bacc"] for v in per.values() if v["fold"] == f])) for f in sorted(set(tfold.values()))}
    return {"threshold": thr, "pooled_bacc": pooled, "per_task": per, "mean_task_bacc": float(np.mean([v["bacc"] for v in per.values()])),
            "mean_task_auroc": float(np.mean([v["auroc"] for v in per.values()])), "fold_bacc": fold_mean,
            "mean_fold_bacc": float(np.mean(list(fold_mean.values())))}


def summarize_strict(y, s, task, tfold):                                   # v2
    """Strict thresholds: for each fold k the threshold is chosen (common.best_threshold) on the OOF logits of the OTHER folds only."""
    from common import auroc, balanced_accuracy, best_threshold

    fold_of = np.array([tfold[int(t)] for t in task])
    per, thr = {}, {}
    for f in sorted(set(tfold.values())):
        o = fold_of != f
        thr[f], _ = best_threshold(y[o], s[o])
    for t in sorted(np.unique(task)):
        mk = task == t
        f = int(tfold[int(t)])
        per[int(t)] = {"bacc": balanced_accuracy(y[mk], s[mk] >= thr[f]), "auroc": auroc(y[mk], s[mk]), "n": int(mk.sum()),
                       "n_pos": int(y[mk].sum()), "fold": f, "threshold": float(thr[f])}
    fold_mean = {f: float(np.mean([v["bacc"] for v in per.values() if v["fold"] == f])) for f in sorted(set(tfold.values()))}
    return {"thresholds_by_fold": {str(k): float(v) for k, v in thr.items()}, "per_task": per,
            "mean_task_bacc": float(np.mean([v["bacc"] for v in per.values()])),
            "mean_task_auroc": float(np.mean([v["auroc"] for v in per.values()])), "fold_bacc": fold_mean,
            "mean_fold_bacc": float(np.mean(list(fold_mean.values())))}


def boot_ci(diff, n=10000, seed=0):
    rng = np.random.default_rng(seed)
    d = np.asarray(diff)
    bs = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def cmd_report(a):
    import loto_v3 as L
    from evaluate import fit_binned

    df, _, meta, ex = F.load_table()
    pm, sub = checked_plan(df)
    folds = {int(t): f for t, f in pm["folds"].items()}
    out = Path(a.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty; choose another --out (results are never overwritten)")
    out.mkdir(parents=True, exist_ok=True)
    pos = {int(r): i for i, r in enumerate(sub.row.to_numpy())}
    y, task = sub.label.to_numpy(), sub.task_id.to_numpy()
    models, missing = {}, []

    def assemble(parts):
        s = np.full(len(sub), np.nan)
        for rows, lg in parts:
            ii = [i for i, r in enumerate(rows) if int(r) in pos]
            s[[pos[int(rows[i])] for i in ii]] = lg[ii]
        return s

    for name in ("b1", "b2"):
        parts, ok = [], True
        for k in range(F.N_FOLDS):
            p = Path(a.baseline) / f"fold{k}"
            if not (p / "DONE.json").exists():
                ok = False; break
            parts.append((np.load(p / "test_rows.npy"), np.load(p / f"{name}_logits.npy")))
        if ok:
            models[name] = assemble(parts)
        else:
            missing.append(name)
    for cid in F.CONFIG_ORDER:
        for ep in range(0, F.EPOCHS + 1):
            parts, ok = [], True
            for k in range(F.N_FOLDS):
                p = Path(a.runs) / cid / f"fold{k}"
                if not (p / "DONE.json").exists():
                    ok = False; break
                parts.append((np.load(p / "test_rows.npy"), np.load(p / f"logits_ep{ep}.npy")))
            if ok:
                models[f"{cid}_ep{ep}"] = assemble(parts)
            else:
                missing.append(f"{cid}_ep{ep}")
    for n, s in list(models.items()):
        if not np.isfinite(s).all():
            raise SystemExit(f"{n}: logits missing for some subset rows")
    # elapsed-time baseline under the same folds (fit on other-fold target rows of the FULL pool, scored on the subset)
    full = df[df.pool & df.usable].copy()
    full["fold"] = full.task_id.map(folds)
    tr_el = np.full(len(sub), np.nan)
    for k in range(F.N_FOLDS):
        fm = ((full.fold != k) & (full.role == "target")).to_numpy()
        lookup, _ = fit_binned(full.t_norm.to_numpy()[fm], full.label.to_numpy()[fm])
        mk = (sub.fold == k).to_numpy()
        tr_el[mk] = lookup(sub.t_norm.to_numpy()[mk])
    models["elapsed_time_norm"] = tr_el
    tfold = {int(t): folds[int(t)] for t in np.unique(task)}
    res_pooled = {n: summarize(y, s, task, tfold) for n, s in models.items()}              # v2: reported, not primary
    res = {n: summarize_strict(y, s, task, tfold) for n, s in models.items()}             # v2: PRIMARY (strict thresholds)
    # selection
    cands = [n for n in res if n.startswith("last") and not n.endswith("_ep0")]
    sel = None
    if cands:
        def rank_key(n):
            cid, ep = n.rsplit("_ep", 1)
            return (-res[n]["mean_task_bacc"], -res[n]["mean_task_auroc"], int(ep), F.FT_CONFIGS[cid]["lr_backbone"], n)
        srt = sorted(cands, key=rank_key)
        best = res[srt[0]]["mean_task_bacc"]
        tied = [n for n in srt if res[n]["mean_task_bacc"] >= best - L.TIE_EPS]
        ba = max(res[n]["mean_task_auroc"] for n in tied)
        tied2 = [n for n in tied if res[n]["mean_task_auroc"] >= ba - L.TIE_EPS]
        sel = sorted(tied2, key=lambda n: (int(n.rsplit("_ep", 1)[1]), F.FT_CONFIGS[n.rsplit("_ep", 1)[0]]["lr_backbone"], n))[0]
    verdict = {}
    tasks = sorted(res["elapsed_time_norm"]["per_task"])

    def vec(n, key="bacc"):
        return np.array([res[n]["per_task"][t][key] for t in tasks])

    def compare(n, ref):
        d = vec(n) - vec(ref)
        lo, hi = boot_ci(d)
        folds_ahead = sum(res[n]["fold_bacc"][f] > res[ref]["fold_bacc"][f] for f in res[n]["fold_bacc"])
        return {"gap_mean_task_bacc": float(d.mean()), "ci95_task_bootstrap": [lo, hi], "tasks_ahead": int((d > 0).sum()),
                "n_tasks": len(tasks), "folds_ahead": int(folds_ahead), "n_folds": F.N_FOLDS}
    if sel and "b2" in res:
        c2 = compare(sel, "b2")
        verdict["rule1_vs_b2"] = {**c2, "selected": sel, "beats_frozen": bool(c2["gap_mean_task_bacc"] >= 0.02     # v2: >= 4 of 5 folds
                                                                             and c2["folds_ahead"] >= math.ceil(0.8 * F.N_FOLDS)
                                                                             and c2["ci95_task_bootstrap"][0] > 0)}
        if "b1" in res:
            verdict["vs_b1_matched_data"] = compare(sel, "b1")
    for n in [x for x in ["b1", "b2", sel] if x and x in res]:
        c = compare(n, "elapsed_time_norm")
        verdict.setdefault("rule2_visually_verified", {})[n] = {**c, "verified": bool(
            c["gap_mean_task_bacc"] >= 0.05 and c["tasks_ahead"] >= math.ceil(0.8 * len(tasks)) and c["folds_ahead"] >= math.ceil(0.8 * F.N_FOLDS))}
    ep0 = [n for n in res if n.endswith("_ep0")]
    if ep0 and "b1" in res:
        verdict["rule3_precision_control"] = {n: {"mean_task_bacc": res[n]["mean_task_bacc"], "b1": res["b1"]["mean_task_bacc"],
                                                  "within_0.01": bool(abs(res[n]["mean_task_bacc"] - res["b1"]["mean_task_bacc"]) <= 0.01)}
                                              for n in ep0}
    R = {"plan": pm, "missing": missing, "selected": sel, "verdict": verdict, "models": res, "models_pooled_threshold": res_pooled,
         "primary": "strict thresholds (fold k threshold chosen on the other folds' OOF logits)", "n_candidates": len(cands)}
    F.atomic_write_json(out / "results.json", R)
    L_ = ["# finetune results (generated by `ft.py report`; read DESIGN.md for the pre-registered rules)", "",
          f"Candidates: {len(cands)}. Missing/incomplete: {missing or 'none'}. Subset rows: {len(sub)}; tasks: {len(tasks)}.", "",
          "Primary = STRICT thresholds (fold k's threshold chosen on the other folds' OOF logits). One fold = one task.", "",
          "| model | strict mean task bacc | mean task AUROC | pooled-thr mean task bacc | per task (strict bacc) |", "|---|---|---|---|---|"]
    for n, r in sorted(res.items(), key=lambda kv: -kv[1]["mean_task_bacc"]):                       # v2
        pt = ", ".join(f"{t}: {v['bacc']:.3f}" for t, v in r["per_task"].items())
        L_.append(f"| {n}{' **(selected)**' if n == sel else ''} | {r['mean_task_bacc']:.4f} | {r['mean_task_auroc']:.4f} | "
                  f"{res_pooled[n]['mean_task_bacc']:.4f} | {pt} |")
    L_ += ["", "## Decision rules", "```json", json.dumps(verdict, indent=1, default=F._jd), "```"]
    (out / "RESULTS.md").write_text("\n".join(L_) + "\n")
    F.log("report ->", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("plan"); p.set_defaults(f=cmd_plan)
    p = sp.add_parser("baseline"); p.add_argument("--fold", type=int, required=True)
    p.add_argument("--out", default=str(F.EXP / "runs" / "baseline")); p.add_argument("--threads", type=int, default=3)
    p.add_argument("--test-epochs", type=int, default=0); p.add_argument("--test-max-rows", type=int, default=0); p.set_defaults(f=cmd_baseline)
    for name, f in (("smoke", cmd_smoke), ("train", cmd_train)):
        p = sp.add_parser(name)
        p.add_argument("--config", default=F.CONFIG_ORDER[0], choices=F.CONFIG_ORDER)
        p.add_argument("--fold", type=int, default=0)
        p.add_argument("--cache", default=str(F.EXP / "cache"))
        p.add_argument("--baseline", default=str(F.EXP / "runs" / "baseline"))
        p.add_argument("--device", default="cuda"); p.add_argument("--amp", default="auto", choices=["auto", "on", "off"])
        p.add_argument("--batch", type=int, default=F.FT_FIXED["batch_size"]); p.add_argument("--eval-batch", type=int, default=64)
        p.add_argument("--workers", type=int, default=4)
        if name == "smoke":
            p.add_argument("--out", required=True); p.add_argument("--steps", type=int, default=12)
            p.add_argument("--check-rows", type=int, default=16); p.add_argument("--eval-rows", type=int, default=512)
            p.add_argument("--cos-tol-fp32", type=float, default=0.9999); p.add_argument("--cos-tol-amp", type=float, default=0.995)
            p.add_argument("--max-reserved-gib", type=float, default=14.0)
        else:
            p.add_argument("--runs", default=str(F.EXP / "runs" / "main")); p.add_argument("--ckpt-every", type=int, default=400)
            p.add_argument("--log-every", type=int, default=50); p.add_argument("--max-steps", type=int, default=0, help="test hook")
        p.set_defaults(f=f)
    p = sp.add_parser("report"); p.add_argument("--out", required=True)
    p.add_argument("--baseline", default=str(F.EXP / "runs" / "baseline")); p.add_argument("--runs", default=str(F.EXP / "runs" / "main"))
    p.set_defaults(f=cmd_report)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
