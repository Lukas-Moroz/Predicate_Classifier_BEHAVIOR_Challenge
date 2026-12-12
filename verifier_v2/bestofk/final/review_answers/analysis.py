"""EXPLORATORY review analysis (2026-12-11) for the course report. Reads frozen inputs only; writes only to
bestofk/final/review_answers/. Nothing here changes a frozen number.

usage: bash review_answers/py.sh review_answers/analysis.py [--part all|q2|q5|q7|q9|q10|q12|q14|q15]
"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V = Path("/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2")
F = V / "bestofk/final"
O = F / "scored"
OUT = F / "review_answers"
S = V / "bestofk/score"
ORACLE = ["batch1_20261207", "batch2_20261207", "trash_att4_20261208", "lunch_att4_20261208", "toys_new_20261208",
          "sortcoll_20261209"]
DETP = ["detsel_b1_20261207", "detsel_b2_20261207b", "detsel_toysnew_20261208", "detsel_sorting_20261209",
        "detsel_collecting_20261209"]
TASKS = ["preparing_lunch_box", "picking_up_toys", "picking_up_trash", "sorting_vegetables",
         "collecting_childrens_toys", "turning_on_radio"]
NAME = {"preparing_lunch_box": "Lunch box", "picking_up_toys": "Toys", "picking_up_trash": "Trash",
        "sorting_vegetables": "Sorting veg.", "collecting_childrens_toys": "Collecting toys", "turning_on_radio": "Radio"}
PRIMARY = "q_amended_proposed"
_meta = {}


def meta(run, ep):
    k = (run, ep)
    if k not in _meta:
        _meta[k] = json.loads((V / "rollout/runs" / run / "shadow" / ep / "meta.json").read_text())
    return _meta[k]


def episodes(kind="so400m"):
    ep = pd.concat([pd.read_parquet(O / f"oracle_{t}_{kind}_opt/episodes.parquet") for t in ORACLE], ignore_index=True)
    m = [meta(r, e) for r, e in zip(ep.run, ep.episode)]
    ep = ep.assign(start_utc=[x["start_utc"] for x in m], instance=[int(x["instance_id"]) for x in m])
    ep = ep.sort_values(["task", "instance", "start_utc"])
    ep["attempt"] = ep.groupby(["task", "instance"]).cumcount() + 1
    return ep


EP = episodes()
PRIM = EP[EP.attempt <= 3]


def oracle_atoms():
    at = pd.concat([pd.read_parquet(O / f"oracle_{t}_so400m/atoms.parquet") for t in ORACLE], ignore_index=True)
    return at.merge(PRIM[["run", "episode"]], on=["run", "episode"]).drop_duplicates(["run", "episode", "atom"])


def det_atoms(suffix=""):
    dirs = [d for d in sorted(O.glob(f"det_detsel_*{suffix}_so400m")) if (suffix != "") == ("_tau" in d.name)]
    at = pd.concat([pd.read_parquet(d / "atoms.parquet") for d in dirs], ignore_index=True)
    return at.merge(PRIM[["run", "episode"]], on=["run", "episode"]).drop_duplicates(["run", "episode", "atom"]), dirs


def metrics(at, rule="end_proposed"):
    """same definition as final_report.atom_metrics"""
    out = {}
    for t, g in at.groupby("task"):
        y, p = g.truth_end.astype(bool), g[rule].astype(bool)
        out[t] = dict(n=int(len(g)), pos=int(y.sum()), acc=float((y == p).mean()),
                      recall=float((y & p).sum() / y.sum()) if y.sum() else float("nan"),
                      spec=float((~y & ~p).sum() / (~y).sum()) if (~y).sum() else float("nan"))
    return out


def md_table(df):
    cols = list(df.columns)
    L = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        L.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(L)


def boot(x, rng, n=10000):
    x = np.asarray(x, float)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    m = x[idx].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


# ------------------------------------------------------------------------------------------------------------------
def q2():
    """flags of the classifier's training pool: kept (usable) vs dropped, as loto_v3.load_data defines usable/pool."""
    ck = json.loads((V / "bestofk/classifier_plus_so400m/classifier.json").read_text())
    dfs = []
    for s in ck["sources"]:
        d = pd.read_parquet(s["samples"], columns=["sample_id", "label", "split", "task_id", "predicate", "flags"])
        dfs.append(d)
    df = pd.concat(dfs, ignore_index=True)
    df["flags"] = df["flags"].fillna("").str.replace("|", ",", regex=False)
    held = set(df.loc[df.split == "test_heldout_task", "task_id"])
    pool = df.split.isin(["train", "val"]) & ~df.task_id.isin(held)
    fl = df["flags"].str.split(",")
    has = lambda name: fl.map(lambda x: name in x)  # noqa: E731
    usable = (df.label >= 0) & ~has("near_occluder") & ~has("not_visible")
    d = df[pool].assign(usable=usable[pool])
    print(f"pool rows {len(d)}; usable {int(d.usable.sum())} (classifier.json train_rows {ck['train_rows']})")
    ex = d.assign(flag=d["flags"].str.split(",")).explode("flag")
    ex = ex[ex.flag != ""]
    t = ex.groupby("flag").agg(pool_rows=("usable", "size"), kept_in_training=("usable", "sum")).reset_index()
    t["dropped"] = t.pool_rows - t.kept_in_training
    t = t.sort_values("pool_rows", ascending=False)
    lab = d.assign(lab=d.label.astype(int)).groupby("lab").size().to_dict()
    return {"pool_rows": int(len(d)), "usable_rows": int(d.usable.sum()), "train_rows_classifier_json": ck["train_rows"],
            "label_counts_pool": lab, "by_flag": t}


def q4_q5():
    at = oracle_atoms()
    out = {}
    # Q4: start default and never-visible atoms
    at["start_no_visible"] = at.n_vis_first == 0
    at["never_visible"] = at.n_vis_lastvis == 0
    out["start_never"] = at.groupby("task").agg(atoms=("atom", "size"), no_visible_frame_in_first10=("start_no_visible", "sum"),
                                                never_visible=("never_visible", "sum"),
                                                final_frame_visible=("final_visible", "sum")).reset_index()
    # Q5: lunch-box negated atom: truth of open(fridge) at the first saved frame and at the end
    rows = pd.concat([pd.read_parquet(O / f"oracle_{t}_so400m/rows.parquet",
                                      columns=["run", "episode", "atom_key", "predicate", "frame_rank", "label", "visible",
                                               "call", "task_name"]) for t in ORACLE], ignore_index=True)
    rows = rows.merge(PRIM[["run", "episode"]], on=["run", "episode"])
    fr = rows[(rows.task_name == "preparing_lunch_box") & (rows.predicate == "open")]
    first = fr.sort_values("frame_rank").groupby(["run", "episode"]).first()
    neg = at[(at.task == "preparing_lunch_box") & (at.predicate == "open")]
    out["fridge"] = dict(episodes=int(len(first)), open_label_at_first_saved_frame=first.label.value_counts().to_dict(),
                         polarity=neg.polarity.value_counts().to_dict(),
                         truth_end_not_open=neg.truth_end.value_counts().to_dict(),
                         start_call_satisfied=neg.start.value_counts().to_dict(),
                         end_proposed_satisfied=neg.end_proposed.value_counts().to_dict(),
                         atom_keys=sorted(neg.atom.unique()))
    return out


def q7():
    out = {}
    for T in DETP:
        de = pd.read_parquet(S / "tables" / T / "detector_extra.parquet", columns=["sample_id", "nouns"])
        sm = pd.read_parquet(S / "tables" / T / "samples.parquet", columns=["sample_id", "task_name", "predicate", "query_text"])
        m = sm.merge(de, on="sample_id")
        for t, g in m.groupby("task_name"):
            out.setdefault(t, set()).update(g.nouns.unique())
    man = {}
    for T in DETP + [f"detsel_{x}_tau0.3" for x in ("20261207", "b2_20261207", "toysnew_20261208", "sorting_20261209",
                                                     "collecting_20261209")]:
        p = S / "tables" / T / "manifest.json"
        if p.exists():
            j = json.loads(p.read_text())
            man[T] = {k: j.get(k) for k in ("detvis_rate_by_task", "oracle_vis_rate_by_task", "atoms_never_detvis", "atoms")}
    return {k: sorted(v) for k, v in out.items()}, man


def q9():
    at = oracle_atoms()
    res = {}
    for t in ("preparing_lunch_box", "collecting_childrens_toys"):
        g = at[at.task == t]
        rows = []
        for a, h in g.groupby("atom"):
            y, p = h.truth_end.astype(bool), h.end_proposed.astype(bool)
            rows.append(dict(atom=a, episodes=len(h), final_frame_visible=int(h.final_visible.sum()),
                             visible_somewhere=int((h.n_vis_lastvis > 0).sum()), true_at_end=int(y.sum()),
                             TP=int((y & p).sum()), FN=int((y & ~p).sum()), FP=int((~y & p).sum()), TN=int((~y & ~p).sum()),
                             recall=float((y & p).sum() / y.sum()) if y.sum() else float("nan"),
                             specificity=float((~y & ~p).sum() / (~y).sum()) if (~y).sum() else float("nan")))
        res[t] = pd.DataFrame(rows)
    return res


def q10_q13():
    at01, d01 = det_atoms("")
    at03, d03 = det_atoms("_tau0.3")
    return metrics(oracle_atoms()), metrics(at01), metrics(at03), [str(d) for d in d01], [str(d) for d in d03]


def q12():
    rows = []
    for t, g in PRIM.groupby("task"):
        hit_r, hit_c = [], []
        for inst, s in g.groupby("instance"):
            mx = s.q_true.max()
            hit_r.append(float((s.q_true == mx).mean()))
            top = s[s[PRIMARY] == s[PRIMARY].max()]
            hit_c.append(float((top.q_true == mx).mean()))
        rows.append(dict(task=NAME[t], scenes=len(hit_r), random_best_pick=float(np.mean(hit_r)),
                         classifier_best_pick=float(np.mean(hit_c))))
    return pd.DataFrame(rows)


def q14():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ep = EP  # all scored attempts, as bok_kcurve.py (any run tag)
    recs = []
    for t in TASKS[:-1]:
        g = ep[ep.task == t]
        rng = np.random.default_rng(0)
        for k in range(1, 5):
            sc = []
            for inst, s in g.groupby("instance"):
                if len(s) < k:
                    continue
                q, e = s.q_true.to_numpy(float), s[PRIMARY].to_numpy(float)
                r = c = p = 0.0
                subs = list(itertools.combinations(range(len(q)), k))
                for sub in subs:
                    qs, es = q[list(sub)], e[list(sub)]
                    r += qs.mean(); c += qs[es == es.max()].mean(); p += qs.max()
                sc.append((r / len(subs), c / len(subs), p / len(subs)))
            if not sc or (k == 4 and len(sc) < len(g.instance.unique())):
                if not sc:
                    continue
            R, C, P = (np.array(x) for x in zip(*sc))
            rec = dict(task=t, k=k, scenes=len(sc), random=R.mean(), classifier=C.mean(), perfect=P.mean(),
                       diff=C.mean() - R.mean())
            for nm, arr in (("random", R), ("classifier", C), ("perfect", P), ("diff", C - R)):
                rec[f"{nm}_lo"], rec[f"{nm}_hi"] = boot(arr, rng)
            recs.append(rec)
    kc = pd.DataFrame(recs)
    # consistency with the frozen KCURVE_so400m.csv (same subsets; CIs use a different rng order, means must match)
    ref = pd.read_csv(F / "results/KCURVE_so400m.csv")
    ref = ref[ref.variant == PRIMARY].merge(kc, on=["task", "k"], suffixes=("_ref", ""))
    maxdiff = float(max((ref[f"{c}_ref"] - ref[c]).abs().max() for c in ("random", "classifier", "perfect")))
    C_R, C_C, C_P = "#9aa5b1", "#2f6db5", "#e0a030"
    fig, axs = plt.subplots(2, 5, figsize=(9.6, 3.9), sharex="col", gridspec_kw=dict(height_ratios=[1.3, 1]))
    for j, t in enumerate(TASKS[:-1]):
        k = kc[kc.task == t]
        ax = axs[0, j]
        for arm, col, lab in (("random", C_R, "Random"), ("classifier", C_C, "Classifier"), ("perfect", C_P, "Perfect")):
            ax.fill_between(k.k, k[f"{arm}_lo"], k[f"{arm}_hi"], color=col, alpha=0.12, lw=0)
            ax.plot(k.k, k[arm], "o-", color=col, label=lab, ms=3)
        ax.set_title(f"{NAME[t]} ({int(k.scenes.max())} scenes)", fontsize=8); ax.tick_params(labelsize=7)
        ax = axs[1, j]
        ax.fill_between(k.k, k.diff_lo, k.diff_hi, color=C_C, alpha=0.25, lw=0)
        ax.plot(k.k, k["diff"], "o-", color=C_C, ms=3); ax.axhline(0, color="k", lw=0.5)
        ax.set_xlabel("K attempts", fontsize=7); ax.set_xticks(k.k); ax.tick_params(labelsize=7)
        ax.set_ylim(-0.02, 0.29)
    axs[0, 0].set_ylabel("mean true $q$\n(band: 95% CI of arm)", fontsize=7)
    axs[1, 0].set_ylabel("Classifier $-$ Random\n(paired 95% CI)", fontsize=7)
    h, lab = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.0), fontsize=7)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / "kcurve_v2.pdf"); plt.close(fig)
    kc.to_csv(OUT / "kcurve_v2.csv", index=False)
    return kc, maxdiff


def q15():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    cols = ["run", "episode", "atom_key", "predicate", "frame", "frame_rank", "is_final", "label", "visible", "call",
            "logit", "task_name", "image_path", "crop_x0", "crop_y0", "crop_x1", "crop_y1", "query_text"]
    orow = pd.concat([pd.read_parquet(O / f"oracle_{t}_so400m/rows.parquet", columns=cols) for t in ORACLE],
                     ignore_index=True).merge(PRIM[["run", "episode", "success"]], on=["run", "episode"])
    picks = []
    # (a) clean simulator crop: lunch-box inside atom, final frame, true and called true
    a = orow[(orow.task_name == "preparing_lunch_box") & (orow.predicate == "inside") & orow.is_final & orow.visible
             & (orow.label == 1) & orow.call].sort_values(["run", "episode", "atom_key"])
    a = a.assign(area=(a.crop_x1 - a.crop_x0) * (a.crop_y1 - a.crop_y0))
    a = a.iloc[(a.area - 250 ** 2).abs().argsort()]  # a readable crop (~250 px side), not a full-frame union
    picks.append(("(a) sim. crop: item inside,\ncalled inside (correct)", a.iloc[0]))
    # (b) radio: successful episode, final frame, radio on, called off
    b = orow[(orow.task_name == "turning_on_radio") & orow.is_final & orow.visible & (orow.label == 1) & ~orow.call
             ].sort_values(["run", "episode"])
    picks.append(("(b) radio ON at the end,\ncalled off (wrong)", b.iloc[0]))
    # (e) collecting: toy not inside the bookcase at the end, called inside
    e = orow[(orow.task_name == "collecting_childrens_toys") & orow.is_final & orow.visible & (orow.label == 0) & orow.call
             ].sort_values(["run", "episode", "atom_key"])
    # detector rows (tau 0.01)
    dcols = cols + ["oracle_flags", "detvis"]
    drow = pd.concat([pd.read_parquet(d / "rows.parquet", columns=dcols) for d in sorted(O.glob("det_detsel_*_so400m"))
                      if "_tau" not in d.name], ignore_index=True).merge(PRIM[["run", "episode"]], on=["run", "episode"])
    # (c) OWLv2 tau=0.01 'detects' both nouns while neither object is geometrically in view (not a closed-container case)
    c = drow[(drow.task_name == "preparing_lunch_box") & drow.detvis & (drow.predicate == "inside")
             & drow.oracle_flags.str.contains("not_visible") & ~drow.oracle_flags.str.contains("container_closed")
             ].sort_values(["run", "episode", "frame"])
    picks.append(("(c) OWLv2 $\\tau$=0.01 'detects' both\nnouns; objects not in view", c.iloc[len(c) // 2]))
    # (d) trash: one detector crop shared by the three can atoms on one frame, simulator labels differ
    tr = drow[(drow.task_name == "picking_up_trash") & drow.detvis]
    grp = tr.groupby(["run", "episode", "frame"])
    shared = None
    for key, g in grp:
        if len(g) >= 3 and g[["crop_x0", "crop_y0", "crop_x1", "crop_y1"]].nunique().max() == 1 and g.label.nunique() > 1:
            shared = g.sort_values("atom_key"); break
    if shared is not None:
        picks.append(("(d) one detector crop for 3 cans;\ntruth " + "/".join(map(str, shared.label.tolist())) + ", all called inside", shared.iloc[0]))
    if len(e):
        picks.append(("(e) toy NOT in bookcase, called\ninside; union crop = full frame", e.iloc[0]))
    fig, axs = plt.subplots(1, len(picks), figsize=(2.3 * len(picks), 2.9))
    prov = []
    for ax, (title, r) in zip(axs, picks):
        im = Image.open(r.image_path).convert("RGB")
        x0, y0, x1, y1 = (int(r[k]) for k in ("crop_x0", "crop_y0", "crop_x1", "crop_y1"))
        ax.imshow(im.crop((x0, y0, x1, y1))); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(title, fontsize=7)
        ax.set_xlabel(f"{r.episode}\nstep {int(r.frame)}, crop {x1 - x0}x{y1 - y0} px", fontsize=6)
        prov.append(dict(panel=title, run=r.run, episode=r.episode, step=int(r.frame), frame_rank=int(r.frame_rank),
                         is_final=bool(r.is_final), atom=r.atom_key, query=r.query_text, sim_label=int(r.label),
                         logit=float(r.logit), call=bool(r.call), crop=[x0, y0, x1, y1], image=r.image_path,
                         oracle_flags=str(r.get("oracle_flags", ""))))
    if shared is not None:
        prov.append(dict(panel="(d) all atoms on that frame", rows=shared[["atom_key", "label", "logit", "call"]]
                         .to_dict("records")))
    fig.tight_layout(); fig.savefig(OUT / "qualitative.pdf", dpi=200); plt.close(fig)
    (OUT / "qualitative_provenance.json").write_text(json.dumps(prov, indent=1, default=str) + "\n")
    return prov


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="all")
    a = ap.parse_args()
    res = {}
    run = lambda p: a.part in ("all", p)  # noqa: E731
    L = ["# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.", ""]
    if run("q2"):
        r = q2()
        L += ["## Q2 training-pool flags", f"pool rows {r['pool_rows']}, usable (trained on) {r['usable_rows']}, "
              f"classifier.json train_rows {r['train_rows_classifier_json']}; label counts in pool {r['label_counts_pool']}",
              "", md_table(r["by_flag"]), ""]
    if run("q5"):
        r = q4_q5()
        L += ["## Q4 start/never-visible atoms (oracle, so400m, primary episodes)", "", md_table(r["start_never"]), "",
              "## Q5 lunch-box negated atom", "```", json.dumps(r["fridge"], indent=1, default=str), "```", ""]
    if run("q7"):
        nouns, man = q7()
        L += ["## Q7 detector noun prompts per task (detector_extra.nouns, primary detector tables)", "```",
              json.dumps(nouns, indent=1), "```", "", "detector-visible vs oracle-visible frame rates (select manifests)",
              "```", json.dumps(man, indent=1), "```", ""]
    if run("q9"):
        r = q9()
        for t, d in r.items():
            L += [f"## Q9 per-atom end calls, {t} (oracle, so400m, proposed rule, primary episodes)", "", md_table(d), ""]
    if run("q10"):
        so, d01, d03, dirs01, dirs03 = q10_q13()
        tab = pd.DataFrame([dict(task=NAME[t], N_sim=so[t]["n"], pos_sim=so[t]["pos"], N_det001=d01[t]["n"],
                                 N_det03=d03[t]["n"], acc_det03=d03[t]["acc"], recall_det03=d03[t]["recall"],
                                 spec_det03=d03[t]["spec"], acc_det001_check=d01[t]["acc"]) for t in TASKS])
        L += ["## Q10/Q13 atom counts and tau=0.3 detector atom calls (primary episodes, proposed rule)",
              f"tau 0.01 dirs: {dirs01}", f"tau 0.3 dirs: {dirs03}", "", md_table(tab), ""]
    if run("q12"):
        L += ["## Q12 best-pick rate: random arm vs classifier (primary, K=3)", "", md_table(q12()), ""]
    if run("q14"):
        kc, md = q14()
        L += ["## Q14 K-curve with 95% bootstrap bands (kcurve_v2.pdf / kcurve_v2.csv)",
              f"max |mean difference| vs frozen KCURVE_so400m.csv: {md:.2e}", "",
              md_table(kc[["task", "k", "scenes", "random", "classifier", "perfect", "diff", "diff_lo", "diff_hi"]]), ""]
    if run("q15"):
        prov = q15()
        L += ["## Q15 qualitative.pdf provenance", "```", json.dumps(prov, indent=1, default=str), "```", ""]
    (OUT / f"analysis_{a.part}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
