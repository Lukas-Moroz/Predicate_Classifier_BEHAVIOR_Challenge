"""open_v2_loto entry point: loto_v3 with the open_v2 patches. Subcommands: run | select | verify-snapshot (final/tracker are refused:
no held-out evaluation before the single M2 milestone, PROTOCOL_V3). Usage via run.sh. See DESIGN.md."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import open_v2_patch as P  # noqa: E402,F401  (applies the patches)
import loto_v3 as L  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("final", "tracker"):
        raise SystemExit("refused: held-out evaluation (final) is for the single M2 milestone; tracker is an INSIDE experiment")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["run", "select", "verify-snapshot"])
    ap.add_argument("--sources", nargs="+", default=L.DEFAULT_SOURCES)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--smoke", action="store_true", help="plumbing only: A_linear + B_linear")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bootstrap", type=int, default=1000)  # unused here; keeps loto_v3's namespace complete
    ap.add_argument("--i-confirm-m1", action="store_true")
    a = ap.parse_args()
    {"run": L.cmd_run, "select": L.cmd_select, "verify-snapshot": L.cmd_verify_snapshot}[a.cmd](a)
