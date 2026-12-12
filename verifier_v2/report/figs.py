import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
V = Path(__file__).resolve().parents[1]; M = V / "model"; E = M / "experiments"; sys.path.insert(0, str(M))
from common import best_threshold
F = Path(__file__).parent / "figs"; F.mkdir(exist_ok=True)
C1, C2, C3, GR = "#0072B2", "#E69F00", "#009E73", "#7f7f7f"   # Okabe-Ito, colorblind-safe
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
def save(fig, name): fig.tight_layout(); fig.savefig(F / f"{name}.png"); fig.savefig(F / f"{name}.pdf"); plt.close(fig); print("wrote", name)

# (a) open_v2 per task, strict thresholds
r = json.load(open(E / "strict_threshold/open_v2/results_open_v2.json"))["open_v2_selected"]["predicates"]["open"]
pf = r["strict"]["per_fold"]; tasks = sorted(pf, key=lambda t: pf[t][0])
m = np.array([pf[t][0] for t in tasks]); e = np.array([pf[t][1] for t in tasks]); x = np.arange(len(tasks))
fig, ax = plt.subplots(figsize=(10, 4))
ax.bar(x - 0.2, m, 0.4, color=C1, label=f"verifier (frozen SigLIP base), mean {m.mean():.2f}")
ax.bar(x + 0.2, e, 0.4, color=GR, label=f"elapsed-time baseline, mean {e.mean():.2f}")
ax.axhline(0.5, color="k", lw=0.8, ls=":"); ax.set_xticks(x, [f"T{t}" for t in tasks], rotation=60, fontsize=8)
ax.set_ylabel("balanced accuracy (held-out task)"); ax.set_ylim(0.3, 1.0)
ax.set_title(f"'Is it open?' on unseen tasks: verifier beats time baseline on {r['strict']['ahead']}/{r['strict']['folds']} tasks (strict thresholds; AUROC {r['auroc_mean_fold']:.2f})", fontsize=10)
ax.legend(loc="lower right", frameon=False, fontsize=9); save(fig, "a_open_v2_per_task")

# (b) AUROC vs strict bacc
s = json.load(open(E / "strict_threshold/results.json")); ftj = json.load(open(E / "finetune/results/main_v2/results.json"))["models"]
fts = json.load(open(E / "strict_threshold/finetune_v2/results_finetune_v2.json"))
ov2 = json.load(open(E / "strict_threshold/open_v2/results_open_v2.json"))["open_v2_selected"]["predicates"]["open"]
rows = []
for name, lab in [("v3_joint", "base, open_hard"), ("spatial_so400m_M2", "so400m, open_hard")]:
    for p, v in s[name]["predicates"].items(): rows.append((p, lab, v["auroc_mean_fold"], v["strict"]["model"], v["strict"]["elapsed"]))
rows.append(("open", "base, open_v2 (all frames)", ov2["auroc_mean_fold"], ov2["strict"]["model"], ov2["strict"]["elapsed"]))
rows.append(("open", "fine-tuned, open_v2 subset", ftj["last4_lr1e-5_ep1"]["mean_task_auroc"], fts["ft_lr1e-5_ep1"]["strict"]["mean_task_bacc"], fts["elapsed_time_norm"]["strict"]["mean_task_bacc"]))
fig, ax = plt.subplots(figsize=(7, 5)); mk = {"open": "o", "inside": "s", "toggled_on": "^"}
cl = {"base, open_hard": C1, "so400m, open_hard": C2, "base, open_v2 (all frames)": C3, "fine-tuned, open_v2 subset": "#CC79A7"}
for p, lab, au, ba, el in rows:
    ax.scatter(au, ba, marker=mk[p], s=80, color=cl[lab], edgecolor="k", lw=0.5)
    ax.annotate(p, (au, ba), xytext=(5, -10), textcoords="offset points", fontsize=8)
ax.plot([0.5, 1], [0.5, 1], color=GR, lw=0.8, ls=":"); ax.set_xlim(0.6, 1); ax.set_ylim(0.5, 0.95)
ax.set_xlabel("AUROC (threshold-free ranking, mean over held-out tasks)"); ax.set_ylabel("balanced accuracy, strict threshold")
for lab, c in cl.items(): ax.scatter([], [], color=c, label=lab, edgecolor="k", lw=0.5)
ax.legend(frameon=False, fontsize=8, loc="upper left"); ax.set_title("Ranks well; fixed threshold loses accuracy on unseen tasks", fontsize=10)
save(fig, "b_auroc_vs_strict_bacc")

# (c) per-task optimal threshold spread, open
def load(d, cid):
    idx = pd.read_parquet(d / "pred_index.parquet"); assert not idx.split.eq("test_heldout_task").any()
    recs = {}
    for l in (d / "oof_results.jsonl").read_text().splitlines():
        if l.strip():
            q = json.loads(l)
            if q["config_id"] == cid: recs[int(q["task_id"])] = q
    sc = np.full(len(idx), np.nan); task = idx.task_id.to_numpy()
    for t in np.unique(task):
        sel = np.flatnonzero(task == t); sc[sel] = np.load(d / "oof_preds" / recs[int(t)]["oof_file"])
    return idx, sc
fig, ax = plt.subplots(figsize=(8, 3.6))
for k, (d, cid, lab, c) in enumerate([(E / "v3_joint", "A_mlp256_do0.5_wd0.01_ep20", "open_hard (5 tasks)", C1),
                                       (E / "open_v2_loto", "C_mlp256_do0.5_wd0.01_ep20", "open_v2 (24 tasks)", C3)]):
    idx, sc = load(d, cid); u = idx.usable.to_numpy() & (idx.predicate == "open").to_numpy()
    y = idx.label.to_numpy()[u].astype(int); sv = sc[u]; task = idx.task_id.to_numpy()[u]
    pooled = best_threshold(y, sv)[0]; per = []
    for t in np.unique(task):
        mm = task == t
        if 0 < y[mm].sum() < mm.sum(): per.append((t, best_threshold(y[mm], sv[mm])[0]))
    vals = np.array([p[1] for p in per])
    ax.scatter(vals, np.full(len(vals), k) + np.random.default_rng(0).uniform(-0.12, 0.12, len(vals)), color=c, s=30, edgecolor="k", lw=0.4)
    ax.plot([pooled, pooled], [k - 0.3, k + 0.3], color="k", lw=2)
    for t, v in per:
        if t in (2, 8): ax.annotate(f"T{t}", (v, k + (0.2 if t == 2 else -0.3)), fontsize=8)
ax.set_yticks([0, 1], ["open_hard (5 tasks)", "open_v2 (24 tasks)"]); ax.set_ylim(-0.6, 1.6)
ax.set_xlabel("best threshold for each task (logit); black bar = one shared threshold")
ax.set_title("Each task wants a different decision threshold ('open')", fontsize=10); save(fig, "c_threshold_spread_open")

# (d) oracle vs detector crops
g = json.load(open(V / "grounding/loto_detector/results.json"))["per_predicate"]
preds = list(g); x = np.arange(len(preds))
fig, ax = plt.subplots(figsize=(6, 4))
o = [g[p]["oracle"]["mean_fold_auroc"] for p in preds]; dd = [g[p]["detector"]["mean_fold_auroc"] for p in preds]
ax.bar(x - 0.2, o, 0.4, color=C1, label="simulator (oracle) crop"); ax.bar(x + 0.2, dd, 0.4, color=C2, label="OWLv2 detector crop")
for i in range(len(preds)): ax.text(x[i] - 0.2, o[i] + 0.01, f"{o[i]:.2f}", ha="center", fontsize=8); ax.text(x[i] + 0.2, dd[i] + 0.01, f"{dd[i]:.2f}", ha="center", fontsize=8)
ax.set_xticks(x, [f"{p}\n({g[p]['n_folds']} folds)" for p in preds]); ax.set_ylabel("AUROC (mean over held-out tasks)"); ax.set_ylim(0.5, 1)
ax.axhline(0.5, color="k", lw=0.8, ls=":"); ax.legend(frameon=False, fontsize=9)
ax.set_title("Grounding: real detector crops vs simulator crops (v3_joint head)", fontsize=10); save(fig, "d_oracle_vs_detector")

# (e) rollout trace: trash inside
pfm = pd.read_parquet(V / "rollout_eval/scores/oracle_v2_v3joint_thrv2/per_frame.parquet")
meta = json.load(open(V / "rollout_eval/scores/oracle_v2_v3joint_thrv2/meta.json"))
t = pfm[(pfm.task_name == "picking_up_trash") & (pfm.predicate == "inside")]
best = None
for (ep, atom), gg in t.groupby(["episode", "atom_key"]):
    gg = gg[gg.visible_scored]
    if gg.label.sum() > 50 and (gg.label == 0).sum() > 200:
        score = gg.label.sum()
        if best is None or score > best[0]: best = (score, ep, atom)
_, ep, atom = best; gg = t[(t.episode == ep) & (t.atom_key == atom)].sort_values("step")
thr = None
for k in ("thresholds_logit",):
    if k in meta: thr = meta[k].get("inside") if isinstance(meta[k], dict) else None
fig, ax = plt.subplots(figsize=(10, 3.6))
yl = (gg.logit.min() - 1, gg.logit.max() + 1)
ax.fill_between(gg.step, yl[0], yl[1], where=gg.label == 1, color=C3, alpha=0.2, step="mid", label="simulator truth: inside")
vis = gg.visible_scored.astype(bool)
ax.plot(gg.step[vis], gg.logit[vis], ".", ms=2, color=C1, label="verifier logit (visible frames)")
if thr is not None: ax.axhline(thr, color="k", lw=1, ls="--", label=f"threshold {thr:.2f}")
lc = "latch_3_0.5"
if lc in gg and gg[lc].max() > 0:
    s0 = gg.step[gg[lc] == 1].iloc[0]; ax.axvline(s0, color=C2, lw=1.5, label="latch first fires")
ax.set_ylim(*yl); ax.set_xlabel("simulation step"); ax.set_ylabel("logit")
ax.set_title(f"Real pi0.5 rollout ({ep}): '{gg.query_text.iloc[0]}'", fontsize=10); ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
save(fig, "e_rollout_trace_trash"); print("trace", ep, atom, "thr", thr)
