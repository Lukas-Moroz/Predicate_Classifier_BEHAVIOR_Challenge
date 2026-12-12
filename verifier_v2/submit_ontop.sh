#!/bin/bash
# ontop: GPU feature extraction for ontop_v2 -> CPU LOTO (arms R and J). Run once from a KOA login shell.
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
cd $V/model
E=$(sbatch --parsable --partition=gpu,kill-shared --account=uh --time=02:00:00 train.sbatch extract $V/data_relational/ontop_v2/samples.parquet 2>/dev/null || sbatch --parsable --partition=gpu,kill-shared --time=02:00:00 train.sbatch extract $V/data_relational/ontop_v2/samples.parquet)
E=${E%%;*}; [[ -z $E ]] && { echo "FAILED: extract"; exit 1; }
echo "ontop extract: $E"
cd $V/model/experiments/ontop_loto && echo "ontop LOTO: $(sbatch --parsable --dependency=afterok:$E loto_cpu.sbatch)"
