#!/bin/bash
# CPU: score the v3_joint head (threshold rule v2) on a rollout table's features, then write the SCORES_V3 draft.  Usage:
#   sbatch score_cpu.sbatch oracle_v2
# Oracle scoring is required (job fails if its features are missing). The detector table (tables/detector_<suffix>) is scored
# too if its features are DONE; otherwise skipped with a note. Existing score dirs are never overwritten (skipped).
#SBATCH --job-name=roll-score
#SBATCH --partition=shared,kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval/logs/slurm-%x-%j.log
unset APPTAINER_BIND SINGULARITY_BIND
set -euo pipefail
E_=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout_eval
NAME=${1:?usage: sbatch score_cpu.sbatch <oracle table name>}
HEAD=${HEAD:-heads/v3joint_A_mlp256_do0.5_wd0.01_ep20_pool.pt}
cd "$E_"
score() {  # score <table dir> <out dir>  -> 0 scored/exists, 1 features missing
    local t=$1 out=$2 sha fd
    sha=$(sha256sum "$t/samples.parquet" | cut -c1-16); fd=features/${sha}_vis
    if [[ ! -s $fd/DONE.json ]]; then echo "no finished features for $t ($fd)"; return 1; fi
    if [[ -e $out ]]; then echo "exists, kept: $out"; return 0; fi
    bash pyrun.sh score_rollouts.py --table "$t" --features "$fd" --head "$HEAD" --threshold-rule v2 --out "$out"
}
echo "[$(date -u '+%F %T')] score $NAME host=$(hostname) job=${SLURM_JOB_ID:-none}"
score "tables/$NAME" "scores/${NAME}_v3joint_thrv2" || exit 3
DET=tables/detector_${NAME#oracle_}; DARGS=()
if [[ -s $DET/samples.parquet ]] && score "$DET" "scores/detector_${NAME#oracle_}_v3joint_thrv2"; then
    DARGS=(--detector "scores/detector_${NAME#oracle_}_v3joint_thrv2")
else echo "detector scoring skipped"; fi
bash pyrun.sh report_v3.py --scores "scores/${NAME}_v3joint_thrv2" "${DARGS[@]}" --out "SCORES_V3_${NAME}.md"
echo "[$(date -u '+%F %T')] done -> SCORES_V3_${NAME}.md"
