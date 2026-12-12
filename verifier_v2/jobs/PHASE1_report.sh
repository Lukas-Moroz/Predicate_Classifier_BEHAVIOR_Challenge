#!/usr/bin/env bash
# Build the two corrected figures and publish a verdict once the LOTO report is complete.
set -euo pipefail
source "$(dirname "$0")/submit_common.sh"
R=$V/report
E=$V/model/experiments/open_v2_so400m
A=$R/figs/a_open_v2_per_task_v2.png
B=$R/figs/b_auroc_vs_strict_bacc_v2.png
if [[ ! -s $A || ! -s $B ]]; then
    cd "$R"
    script=$(mktemp "$R/.phase1_figs.XXXXXX.py")
    trap 'rm -f "$script"' EXIT
    sed -e '/^# (c)/,$d' \
        -e '/^import numpy, sys/d' \
        -e 's/import numpy as np, pandas as pd/import numpy as np/' \
        -e '/^from common import best_threshold/d' \
        -e '/^def save(fig, name)/c\def save(fig, name):\n    fig.tight_layout()\n    with (F / f"{name}_v2.png").open("xb") as output:\n        fig.savefig(output, format="png")\n    plt.close(fig)' \
        -e 's/balanced accuracy (held-out task)/balanced accuracy (left-out task (LOTO))/' \
        -e 's/mean over held-out tasks/mean over LOTO tasks/' \
        -e 's/base, open_hard/base, v3_joint datasets (open_hard\/inside_v2\/toggled_v1)/g' \
        -e 's/so400m, open_hard/so400m, v3_joint datasets (open_hard\/inside_v2\/toggled_v1)/g' \
        figs.py > "$script"
    # Either PNG may have been published before an interruption.
    sed -i '/    fig.tight_layout()/a\    if (F / f"{name}_v2.png").exists():\n        plt.close(fig)\n        return' "$script"
    bash pyrun.sh "$script"
fi
results=$E/report.json
if [[ ! -s $results && -s $E/selection.json ]]; then
    # The original Slurm job normally runs report.py. Recover separately if
    # its fit and selection stages finished without producing the report.
    out=$R/open_v2_so400m_recheck
    mkdir -p "$out"
    results=$out/report.json
    if [[ ! -s $results || ! -s $out/REPORT.md ]]; then
        APPTAINERENV_REPORT_OUT=$out bash "$jobs/behavior_cpu.sh" "$out" "$E/report.py"
    fi
fi
if [[ ! -s $results ]]; then
    echo "Pending the completed LOTO report for job 15716462."
    if command -v sacct >/dev/null; then
        sacct -X -n -j 15716462 -o JobID,State,ExitCode,Elapsed
    fi
    exit 0
fi
bash "$R/pyrun.sh" "$jobs/phase1_verdict.py" "$results" "$R/VERDICT.md"
