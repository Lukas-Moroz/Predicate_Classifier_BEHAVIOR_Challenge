"""Patches applied to v3_joint/loto_v3.py (never edited) for the open_v2_loto experiment. Imported by loto_open_v2.py AND, via the
patched worker initializer, by every spawn worker (so the same patches are active in the workers). See DESIGN.md."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3 = HERE.parent / "v3_joint"
for p in (str(V3), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import loto_v3 as L  # noqa: E402

FEAT_TAG = "868c803f10b2c2c1"
SRC = f"{L.FEAT}/{FEAT_TAG}/features.pt::{L.V2}/train_sets/open_v2/samples.parquet"
# DESIGN.md "Reduced grid": complete and fixed. Each is an ep20 fit; its ep5 sibling is the epoch-5 snapshot of the same fit.
FITS = ["A_mlp256_do0.5_wd0.01", "A_mlp256_do0.5_wd0.0001", "A_mlp64_do0.5_wd0.01", "A_linear_wd0.01",
        "B_linear_wd0.0001", "B_mlp256_do0.5_wd0.01", "C_mlp256_do0.5_wd0.01"]
SMOKE_FITS = ["A_linear_wd0.01", "B_linear_wd0.0001"]


def grid(fits):
    ids = {f"{f}_ep20" for f in fits} | {f"{f}_ep5" for f in fits}
    out = [c for c in L.all_configs() if c["id"] in ids]
    assert len(out) == 2 * len(fits), (len(out), fits)
    return out


_orig_valid, _orig_load = L.valid_configs, L.load_data


def valid_configs(meta, smoke=False):
    cfgs = grid(SMOKE_FITS if smoke else FITS)
    bad = [c["id"] for c in cfgs if c["input"] not in meta["valid_inputs"]]
    if bad:
        raise ValueError(f"inputs not valid for these sources: {bad} (valid: {meta['valid_inputs']})")
    return cfgs


def load_data(sources, need_inputs=True):
    df, X, zs, meta = _orig_load(sources, need_inputs)
    if need_inputs and "B" in meta["valid_inputs"]:
        d = X["A"].shape[1] // 3            # A = [img, txt, img*txt]; B = image embedding only (a view, no copy)
        X["B"] = X["A"][:, :d]
    return df, X, zs, meta


_orig_worker_init = L._worker_init


def worker_init(sources, threads):   # module-level in THIS module: spawn workers import open_v2_patch before running it
    return _orig_worker_init(sources, threads)


_orig_md = L.write_selection_md


def write_selection_md(o, s):
    _orig_md(o, s)
    p = o.root / "selection.md"
    p.write_text(p.read_text().replace("# v3_joint LOTO selection", "# open_v2_loto LOTO selection", 1))


L.DEFAULT_SOURCES = [SRC]
L.SRC["open_v2"] = SRC
L.valid_configs = valid_configs
L.load_data = load_data
L._worker_init = worker_init
L.write_selection_md = write_selection_md
