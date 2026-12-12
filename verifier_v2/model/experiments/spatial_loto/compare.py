"""Tabulate per predicate: LOTO balanced accuracy of v3_joint's winner vs spatial candidates vs elapsed-time baseline, and the
PROTOCOL_V3 'visually verified' rule (gap >= 0.05 and ahead in >= ceil(0.8*folds)). Reads selection.json files only.

  bash pyrun.sh compare.py --tags siglip-base-p16-384 siglip-so400m-p14-384 [--runs-dir runs] [--out compare]
Candidates per encoder: the best config of each input family (G, GC, S2, S2C, S4, S4C, AT, ATC; best by the v3_joint rule within
the family) and the encoder's overall selected config. Only the single model finally selected (final_m2.py select) is a
pre-specified verdict; the per-family rows are exploratory (several candidates per predicate -> selection effect).
Also: sanity check G vs v3_joint input A (same pooled definition) config by config.
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import splib as S  # noqa: E402

HERE = S.HERE
MARGIN = S.L3.MARGIN_GAP


def vv(per_pred_row, elapsed_pf, p):
    m = per_pred_row["per_predicate"][p]
    e = elapsed_pf[p]["per_fold"]
    folds = sorted(m["folds"], key=int)
    ahead = [t for t in folds if m["folds"][t]["bacc"] > e[t]["bacc"]]
    need = math.ceil(0.8 * len(folds))
    gap = m["mean_fold_bacc"] - elapsed_pf[p]["mean_fold_bacc"]
    return {"bacc": m["mean_fold_bacc"], "auroc": m["mean_fold_auroc"], "gap": gap, "ahead": len(ahead), "n": len(folds),
            "need": need, "verified": bool(gap >= MARGIN and len(ahead) >= need)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=list(S.TAGS))
    ap.add_argument("--runs-dir", default=str(HERE / "runs"))
    ap.add_argument("--out", default=str(HERE / "compare"))
    ap.add_argument("--v3", default=str(S.V3DIR / "selection.json"))
    ap.add_argument("--suffix", default="")
    ap.add_argument("--smoke", action="store_true", help="plumbing: tolerate missing/NaN, label output as smoke")
    a = ap.parse_args()
    v3 = json.loads(Path(a.v3).read_text())
    runs = {}
    for t in a.tags:
        p = Path(a.runs_dir) / f"{t}{a.suffix}" / "selection.json"
        if not p.exists():
            print(f"missing {p}: skipped"); continue
        runs[t] = json.loads(p.read_text())
    if not runs:
        raise SystemExit("no spatial selection.json found")
    preds = sorted(v3["selected"]["per_predicate"])
    base0 = v3["baselines_loto"]
    el0 = {p: base0[p]["elapsed_time_norm"] for p in preds}
    tag_note = "SMOKE (plumbing only, not a result)" if a.smoke else ""
    L = [f"# spatial vs v3_joint: LOTO comparison {tag_note}\n",
         "Balanced accuracy = mean over the predicate's LOTO folds at that config's one pooled-OOF threshold. 'elapsed' = normalised "
         "elapsed-time baseline (non-visual), NOT wall-clock. Rule: gap >= 0.05 and ahead in >= ceil(0.8 folds).",
         "Only the single model selected by `final_m2.py select` carries a pre-specified verdict; other rows are exploratory.\n"]
    cand = [("v3_joint", v3["selected"]["config_id"], next(r for r in v3["ranking"] if r["config_id"] == v3["selected"]["config_id"]), v3, "v3_joint winner")]
    flags = []
    for t, s in runs.items():
        by = {r["config_id"]: r for r in s["ranking"]}
        if s.get("partial") or s.get("smoke"):
            flags.append(f"{t}: {'SMOKE' if s.get('smoke') else 'PARTIAL (missing ' + str(len(s['missing_configs'])) + ' configs)'}")
        for fam, cid in s["family_best"].items():
            cand.append((t, cid, by[cid], s, f"family {fam}" + (" (encoder's selected)" if cid == s["selected"]["config_id"] else "")))
        if s["selected"]["config_id"] not in s["family_best"].values():
            cand.append((t, s["selected"]["config_id"], by[s["selected"]["config_id"]], s, "encoder's selected"))
    if flags:
        L.append("**Flags:** " + "; ".join(flags) + "\n")
    # elapsed baselines must agree across runs (feature-independent)
    for t, s in runs.items():
        if s["baselines_loto"] is None:
            continue
        for p in preds:
            e = s["baselines_loto"][p]["elapsed_time_norm"]["mean_fold_bacc"]
            if not a.smoke and abs(e - (el0[p]["mean_fold_bacc"] if isinstance(el0[p], dict) else el0[p])) > 1e-9:
                L.append(f"WARNING: elapsed baseline for {p} differs between v3_joint ({el0[p]['mean_fold_bacc'] if isinstance(el0[p], dict) else el0[p]}) and {t} ({e})")
    L.append("## Macro summary\n\n| source | config | role | macro bacc | macro AUROC |\n|---|---|---|---|---|")
    for src, cid, r, s, role in cand:
        L.append(f"| {src} | {cid} | {role} | {r['macro_bacc']:.3f} | {r['macro_auroc']:.3f} |")
    res = {"candidates": []}
    for p in preds:
        e = el0[p]
        L.append(f"\n## {p}  (elapsed-time baseline {e['mean_fold_bacc']:.3f} / {e['mean_fold_auroc']:.3f}; "
                 f"zero-shot sigmoid {base0[p]['zeroshot_sigmoid']['mean_fold_bacc']:.3f})\n")
        L.append("| source | config | role | bacc | AUROC | elapsed bacc | gap | folds ahead | verified |\n|---|---|---|---|---|---|---|---|---|")
        for src, cid, r, s, role in cand:
            if s["baselines_loto"] is None or p not in r["per_predicate"]:
                continue
            ep = {q: s["baselines_loto"][q]["elapsed_time_norm"] for q in preds}
            v = vv(r, ep, p)
            res["candidates"].append({"source": src, "config_id": cid, "role": role, "predicate": p, **v})
            L.append(f"| {src} | {cid} | {role} | {v['bacc']:.3f} | {v['auroc']:.3f} | {ep[p]['mean_fold_bacc']:.3f} | "
                     f"{v['gap']:+.3f} | {v['ahead']}/{v['n']} (need {v['need']}) | {'**YES**' if v['verified'] else 'no'} |")
    if "siglip-base-p16-384" in runs:   # sanity: G == v3_joint A
        s = runs["siglip-base-p16-384"]
        a_rows = {r["config_id"]: r for r in v3["ranking"]}
        L.append("\n## Sanity: spatial-base `G_*` vs v3_joint `A_*` (same config, same pooled definition; GPU features re-extracted)\n")
        L.append("| config | v3_joint macro | G macro | diff | " + " | ".join(f"{p} diff" for p in preds) + " |\n|---|---|---|---|" + "---|" * len(preds))
        diffs = []
        for r in s["ranking"]:
            if not r["config_id"].startswith("G_"):
                continue
            ra = a_rows.get("A_" + r["config_id"][2:])
            if ra is None:
                continue
            d = r["macro_bacc"] - ra["macro_bacc"]; diffs.append(abs(d))
            L.append(f"| {r['config_id']} | {ra['macro_bacc']:.3f} | {r['macro_bacc']:.3f} | {d:+.4f} | " + " | ".join(
                f"{r['per_predicate'][p]['mean_fold_bacc'] - ra['per_predicate'][p]['mean_fold_bacc']:+.4f}" for p in preds) + " |")
        if diffs:
            L.append(f"\nmax |macro diff| over {len(diffs)} configs: {max(diffs):.4f}")
    outd = Path(a.out); outd.mkdir(parents=True, exist_ok=True)
    name = "compare_smoke" if a.smoke else "compare"
    if (outd / f"{name}.md").exists() and not a.smoke:
        name += "_" + __import__("time").strftime("%Y%m%dT%H%M%S")   # never overwrite an earlier comparison
    (outd / f"{name}.md").write_text("\n".join(L) + "\n")
    (outd / f"{name}.json").write_text(json.dumps(res, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
