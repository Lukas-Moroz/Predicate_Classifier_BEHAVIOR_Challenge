"""ontop_loto entry point: loto_v3 with the ontop patches. Subcommands: run | select (final/tracker refused: no held-out
evaluation before the single M2 milestone). Arms: R = ontop_v2 only, full v3 grid (primary); J = v3 sources + ontop_v2,
v3 winner config only (sensitivity). Usage via run.sh. See DESIGN.md."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ontop_patch as P  # noqa: E402  (applies the patches)
import loto_v3 as L  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("final", "tracker"):
        raise SystemExit("refused: held-out evaluation is for the single M2 milestone; tracker is an INSIDE experiment")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["run", "select"])
    ap.add_argument("--arm", choices=["R", "J"], required=True)
    ap.add_argument("--sources", nargs="+", default=None, help="default: R -> ontop_v2; J -> v3 defaults + ontop_v2")
    ap.add_argument("--out", default=None, help="default: <this dir>/<arm>")
    ap.add_argument("--smoke", action="store_true", help="plumbing only: A_linear_wd0.0001 ep5/ep20")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bootstrap", type=int, default=1000)  # unused; keeps loto_v3's namespace complete
    ap.add_argument("--i-confirm-m1", action="store_true")
    a = ap.parse_args()
    P.ARM["name"] = a.arm
    if a.sources is None:
        a.sources = [P.SRC] if a.arm == "R" else list(L.DEFAULT_SOURCES) + [P.SRC]
    a.out = a.out or str(HERE / a.arm)
    {"run": L.cmd_run, "select": L.cmd_select}[a.cmd](a)
