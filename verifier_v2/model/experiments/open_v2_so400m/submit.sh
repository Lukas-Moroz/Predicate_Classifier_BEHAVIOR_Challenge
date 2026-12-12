#!/bin/bash
# One command (KOA login shell): GPU so400m extraction for open_v2 -> CPU LOTO + select + paired report (afterok).
D=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_so400m
cd "$D"
E=$(sbatch --parsable --partition=gpu --account=uh extract_gpu.sbatch 2>/dev/null || sbatch --parsable --partition=gpu extract_gpu.sbatch)
E=${E%%;*}; [[ -n $E ]] || { echo "FAILED: extract"; exit 1; }
echo "extract: $E"
echo "loto+report: $(sbatch --parsable --dependency=afterok:$E loto_cpu.sbatch)"
