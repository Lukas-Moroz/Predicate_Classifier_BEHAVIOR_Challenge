"""Truth-label versions of the training sets (user decision 2026-12-01).

Principle: a label is the simulator's truth for that instance at the aligned frame. -1 is reserved for rows whose
truth is genuinely unknown (no raw value). Visibility / near-threshold / offset doubts stay as FLAGS; whether a
flagged row is used for training is a separate filter decision (see TRUTH_SETS.md), not a label decision.

Sources are never modified. Outputs: train_sets/open_v2_truth/ and train_sets/inside_v2_truth/.
Rows relabeled get the extra flag `relabeled_truth` (original flags kept; flags are ','-joined for open, '|' for inside).
"""
import hashlib, json
from pathlib import Path
import pandas as pd

V = Path(__file__).resolve().parents[1]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def add_flag(f, new, sep):
    return new if not f else f"{f}{sep}{new}"


def build(src, dst, raw_col, sep, rule):
    s = pd.read_parquet(V / src / "samples.parquet")
    x = pd.read_parquet(V / src / "samples_extra.parquet")
    m = s.merge(x[["sample_id", raw_col]], on="sample_id", how="left", validate="one_to_one")
    assert len(m) == len(s)
    unk = m["label"] == -1
    raw = m[raw_col]
    ok = unk & raw.isin([0, 1])
    # consistency: on already-labelled rows the raw value must equal the label
    lab = ~unk & raw.isin([0, 1])
    agree = float((raw[lab] == m.loc[lab, "label"]).mean())
    assert agree > 0.999, (src, "raw value disagrees with existing labels", agree)
    m.loc[ok, "label"] = raw[ok].astype(int)
    m.loc[ok, "flags"] = m.loc[ok, "flags"].map(lambda f: add_flag(f, "relabeled_truth", sep))
    out = V / dst
    out.mkdir(parents=True, exist_ok=True)
    m[s.columns].to_parquet(out / "samples.parquet", index=False)
    x.to_parquet(out / "samples_extra.parquet", index=False)
    st = {"source": src, "rows": len(m), "was_unknown": int(unk.sum()), "relabeled": int(ok.sum()),
          "still_unknown": int((m["label"] == -1).sum()), "raw_vs_label_agreement_on_labelled": agree,
          "relabeled_true": int(raw[ok].sum()), "rule": rule,
          "sha256": {"samples.parquet": sha(out / "samples.parquet")}}
    (out / "manifest.json").write_text(json.dumps(st, indent=1))
    print(json.dumps(st, indent=1))


build("train_sets/open_v2", "train_sets/open_v2_truth", "label_raw", ",",
      "label = simulator Open value (label_raw); previously -1 near-threshold rows keep their flags")
build("train_sets/inside_v2", "train_sets/inside_v2_truth", "label_geometry", "|",
      "label = simulator Inside value (label_geometry, offline geometry == replay-verified); not_visible etc. stay flags")
