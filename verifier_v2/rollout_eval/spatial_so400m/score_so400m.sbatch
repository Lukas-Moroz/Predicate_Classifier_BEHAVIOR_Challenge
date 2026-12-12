#!/bin/bash
# CPU: ext texts -> score the rollout table with the so400m GC head (pooled + rule-v2 thresholds) -> paired report vs v3_joint.
#   sbatch score_so400m.sbatch oracle_v2        (from rollout_eval/spatial_so400m; normally chained by submit.sh)
# Needs: heads/so400m_GC_mlp64_do0.5_wd0.01_ep20_pool.pt (fit_head_gc.py) and features/<table-sha16>_vis/DONE.json.
#SBATCH --job-name=roll-so4-score
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/spatial_so400m/logs/slurm-%x-%j.log
unset APPTAINER_BIND SINGULARITY_BIND
set -euo pipefail
E_=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
NAME=${1:?usage: sbatch score_so400m.sbatch <table name, e.g. oracle_v2>}
cd "$E_"
export OMP_NUM_THREADS=4
T=tables/$NAME; FD=spatial_so400m/features/$(sha256sum "$T/samples.parquet" | cut -c1-16)_vis
[[ -s $FD/DONE.json ]] || { echo "no finished so400m features: $FD" >&2; exit 3; }
[[ -s spatial_so400m/heads/so400m_GC_mlp64_do0.5_wd0.01_ep20_pool.pt ]] || bash pyrun.sh spatial_so400m/fit_head_gc.py
bash pyrun.sh spatial_so400m/ext_texts.py --features "$FD"
for R in pooled v2; do
    OUT=spatial_so400m/scores/${NAME}_so400mGC_thr$R
    [[ -e $OUT ]] && { echo "exists, kept: $OUT"; continue; }
    mkdir -p spatial_so400m/scores
    bash pyrun.sh score_rollouts.py --table "$T" --features "$FD" --head-callable "spatial_so400m/gc_head.py:score_$R" --out "$OUT" > /dev/null
done
BASE=scores/${NAME}_v3joint_thrv2; [[ -d $BASE ]] || { echo "no base scores $BASE" >&2; exit 4; }
bash pyrun.sh spatial_so400m/report_so400m.py --base "$BASE" \
    --so400m spatial_so400m/scores/${NAME}_so400mGC_thrv2 spatial_so400m/scores/${NAME}_so400mGC_thrpooled --out spatial_so400m/SCORES_SO400M_${NAME}.md
echo "[$(date -u '+%F %T')] done -> spatial_so400m/SCORES_SO400M_${NAME}.md"
