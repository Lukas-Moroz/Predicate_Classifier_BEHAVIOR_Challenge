"""open_v2_so400m LOTO: identical to open_v2_loto (same patches, grid, folds, selection) except the feature source is the
so400m features.pt in this folder. Subcommands: run | select | verify-snapshot. 'final'/'tracker' refused (no held-out)."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "open_v2_loto"))
import open_v2_patch as P  # noqa: E402  (applies the open_v2 patches: 7-fit grid, B view, worker init)
import loto_v3 as L  # noqa: E402

FEAT_DIR = HERE / "features" / P.FEAT_TAG          # same samples sha16 (868c803f10b2c2c1) as the base run
SRC_SO400M = f"{FEAT_DIR}/features.pt::{L.V2}/train_sets/open_v2/samples.parquet"
L.DEFAULT_SOURCES = [SRC_SO400M]
L.SRC["open_v2_so400m"] = SRC_SO400M
_md = L.write_selection_md


def write_selection_md(o, s):
    _md(o, s)
    p = o.root / "selection.md"
    p.write_text(p.read_text().replace("# open_v2_loto LOTO selection", "# open_v2_so400m LOTO selection (so400m encoder)", 1))


L.write_selection_md = write_selection_md

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("final", "tracker"):
        raise SystemExit("refused: no held-out evaluation in this experiment")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["run", "select", "verify-snapshot"])
    ap.add_argument("--sources", nargs="+", default=L.DEFAULT_SOURCES)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--smoke", action="store_true", help="plumbing only: A_linear + B_linear")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--i-confirm-m1", action="store_true")
    a = ap.parse_args()
    assert "so400m" in str(a.sources[0]) or "open_v2_so400m" in str(a.sources[0]), a.sources
    {"run": L.cmd_run, "select": L.cmd_select, "verify-snapshot": L.cmd_verify_snapshot}[a.cmd](a)
