"""Derived OPEN training set that keeps the hard near-threshold examples (user decision, 2026-11-30).

data/samples.parquet marks 591 rows -1: all are borderline (door 3.9-6.8 % open; flags near_threshold_strict /
transition_window / offset_ambiguous). Their simulator answer is well defined. On every labelled row,
label == (open_frac > 0.05) holds exactly, so this script gives them that label and appends the flag
`relabeled_hard`. Their original flags are kept, so evaluation can still report them as a separate slice.
The source files are not modified. Output: train_sets/open_hard/{samples.parquet, samples_extra.parquet, manifest.json}
"""
import hashlib, json, shutil, sys
from pathlib import Path
import pandas as pd

V2 = Path(__file__).resolve().parents[1]
src, src_x = V2 / "data/samples.parquet", V2 / "data/samples_extra.parquet"
out = V2 / "train_sets/open_hard"
out.mkdir(parents=True, exist_ok=True)

d = pd.read_parquet(src)
x = pd.read_parquet(src_x)[["sample_id", "open_frac"]]
m = d.merge(x, on="sample_id", how="left", validate="one_to_one")
assert len(m) == len(d) and m["open_frac"].notna().all()
lab = m["label"] >= 0
rule = (m["open_frac"] > 0.05).astype(int)
assert (rule[lab] == m.loc[lab, "label"]).all(), "rule does not reproduce existing labels"
hard = ~lab
m.loc[hard, "label"] = rule[hard]
m.loc[hard, "flags"] = m.loc[hard, "flags"].map(lambda f: f"{f},relabeled_hard" if f else "relabeled_hard")
m = m[d.columns]
assert (m["label"] >= 0).all()
m.to_parquet(out / "samples.parquet", index=False)
shutil.copy2(src_x, out / "samples_extra.parquet")

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
manifest = {"source": {str(src): sha(src), str(src_x): sha(src_x)},
            "output": {str(out / "samples.parquet"): sha(out / "samples.parquet")},
            "rows": len(m), "relabeled_hard": int(hard.sum()),
            "relabeled_true": int(rule[hard].sum()), "relabeled_false": int((1 - rule[hard]).sum()),
            "rule": "label = open_frac > 0.05 (verified to equal every existing label)"}
(out / "manifest.json").write_text(json.dumps(manifest, indent=1))
print(json.dumps(manifest, indent=1))
