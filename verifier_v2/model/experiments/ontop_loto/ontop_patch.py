"""Patches applied in memory to v3_joint/loto_v3.py (never edited) for ontop_loto. Imported by loto_ontop.py and, via the
module-level worker initializer below, by every spawn worker. See DESIGN.md."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3 = HERE.parent / "v3_joint"
for p in (str(V3), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

import loto_v3 as L  # noqa: E402

FEAT_TAG = "c52c3500f3df8d92"
SRC = f"{L.FEAT}/{FEAT_TAG}/features.pt::{L.V2}/data_relational/ontop_v2/samples.parquet"
RELATIONAL = ("ontop", "nextto", "touching", "under")
DROP_PREDICATES = ("under",)
EXTRA_UNUSABLE = ["conflicting_referent"]      # relational-table rows only
J_FIT = "A_mlp256_do0.5_wd0.01"                 # v3_joint selected config (selection.json)
ARM = {"name": "R"}                             # set by loto_ontop.py in the main process (grid only)


def _grid(fits):
    ids = {f"{f}_ep20" for f in fits} | {f"{f}_ep5" for f in fits}
    out = [c for c in L.all_configs() if c["id"] in ids]
    assert len(out) == 2 * len(fits), (len(out), fits)
    return out


_orig_valid, _orig_load, _orig_worker_init, _orig_md = L.valid_configs, L.load_data, L._worker_init, L.write_selection_md


def valid_configs(meta, smoke=False):
    if smoke:
        cfgs = _grid(["A_linear_wd0.0001"])
    elif ARM["name"] == "J":
        cfgs = _grid([J_FIT])
    else:
        cfgs = _orig_valid(meta, False)          # full v3 grid restricted to valid inputs (A only here)
    bad = [c["id"] for c in cfgs if c["input"] not in meta["valid_inputs"]]
    if bad:
        raise ValueError(f"inputs not valid for these sources: {bad} (valid: {meta['valid_inputs']})")
    return cfgs


def load_data(sources, need_inputs=True):
    df, X, zs, meta = _orig_load(sources, need_inputs)
    rel = df.predicate.isin(RELATIONAL).to_numpy()
    keep = ~df.predicate.isin(DROP_PREDICATES).to_numpy()
    idx = np.flatnonzero(keep)
    df = df.iloc[idx].reset_index(drop=True)
    rel = rel[idx]
    if need_inputs:
        import torch
        ti = torch.from_numpy(idx)
        X = {k: v[ti] for k, v in X.items()}
    zs = {k: v[idx] for k, v in zs.items()}
    cr = L.flag_mask(df["flags"], EXTRA_UNUSABLE)
    df["usable"] = df.usable.to_numpy() & ~(rel & np.asarray(cr))
    meta["predicates"] = sorted(df.predicate.unique())
    meta["ontop_loto_patch"] = {"dropped_predicates": list(DROP_PREDICATES), "rows_dropped": int((~keep).sum()),
                                "extra_unusable_flags_relational_only": EXTRA_UNUSABLE,
                                "relational_rows_made_unusable": int((rel & np.asarray(cr)).sum())}
    # valid inputs must be recomputed for the kept predicates (v3 logic: B only with one predicate; C needs counterparts)
    vi = ["A"] + (["B"] if len(meta["predicates"]) == 1 else []) + (["C"] if "C" in meta["valid_inputs"] else [])
    meta["valid_inputs"] = vi
    return df, X, zs, meta


def worker_init(sources, threads):   # module-level here: spawn workers import ontop_patch before running it
    return _orig_worker_init(sources, threads)


def write_selection_md(o, s):
    _orig_md(o, s)
    p = o.root / "selection.md"
    p.write_text(p.read_text().replace("# v3_joint LOTO selection", f"# ontop_loto arm {ARM['name']} LOTO selection", 1))


L.SRC["ontop_v2"] = SRC
L.valid_configs = valid_configs
L.load_data = load_data
L._worker_init = worker_init
L.write_selection_md = write_selection_md
