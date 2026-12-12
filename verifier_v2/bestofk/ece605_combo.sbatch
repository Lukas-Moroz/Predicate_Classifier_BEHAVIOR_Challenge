#!/bin/bash
#SBATCH --account=ece605
#SBATCH --partition=ece605
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX-A4000:8
#SBATCH --cpus-per-task=40
#SBATCH --mem=200G
#SBATCH --time=20:00:00
#SBATCH --job-name=bestofk_combo
# One ece605 job (QOS singlejob) doing two things side by side:
#  * GPUs 0,1: SigLIP feature extraction of bestofk/inside_new/pool for base and so400m (the unchanged
#    jobs/dataset_features.sbatch pipeline, one GPU each). The uh GPU queue estimated a 1-week wait.
#  * GPUs 2-7: 3 sim+server rollout pairs, same worker/claim logic as shadow_multi_local.sbatch, but each item names
#    its task: "TASK:RUN_TAG:INDEX". Server env node-local (PI05_LOCAL), as in shadow_multi_local.sbatch.
# Env: ITEMS, FEATURES (default "base so400m"; empty = none).
set -u
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
ROLL=$V/rollout
N=$V/bestofk/inside_new
P=/mnt/lustre/koa/scratch/lmoroz/og/pi05
TAR=$ROLL/runtime/local_env/pi05_local.tar
unset APPTAINER_BIND SINGULARITY_BIND
export OMNI_KIT_ACCEPT_EULA=YES
module load tools/Singularity/latest 2>/dev/null || true
GPUS=(${CUDA_VISIBLE_DEVICES//,/ })
echo "=== $(hostname -s) job $SLURM_JOB_ID: GPUs [${CUDA_VISIBLE_DEVICES}] ==="
nvidia-smi -L

# ---- features (background), one GPU each
FEATURES=${FEATURES-"base so400m"}
k=0
for enc in $FEATURES; do
    g=${GPUS[$k]}; k=$((k + 1))
    ( export CUDA_VISIBLE_DEVICES=$g SLURM_CPUS_PER_TASK=8
      echo "[$(date -u +%T)] features $enc on GPU $g"
      bash "$V/jobs/dataset_features.sbatch" "$V" "$enc" "$N/pool/samples.parquet" "$N/$enc" inside_new \
          > "$N/logs/feat_${enc}_ece605_${SLURM_JOB_ID}.out" 2>&1
      echo "[$(date -u +%T)] features $enc exit $?" ) &
done

# ---- node-local server env
LOC=/tmp/lm_pi05_${SLURM_JOB_ID}
mkdir -p "$LOC"
tar -xf "$TAR" -C "$LOC" || { echo "unpack failed"; exit 3; }
for l in "$LOC"/openpi-comet-b1k/.venv/bin/python*; do
    [ -L "$l" ] || continue
    t=$(readlink "$l"); ln -sfn "${t/#$P/$LOC}" "$l"
done
sed -i "s#$P#$LOC#g" "$LOC"/openpi-comet-b1k/.venv/pyvenv.cfg "$LOC"/openpi-comet-b1k/.venv/lib/python3.11/site-packages/*.pth
( cd /tmp && timeout 300 "$LOC/openpi-comet-b1k/.venv/bin/python" -c "import jax, openpi, openpi_client" ) \
    || { echo "local env broken"; exit 4; }
export PI05_LOCAL=$LOC

# ---- rollouts on the remaining GPUs
RG=("${GPUS[@]:$k}")
NPAIRS=$(( ${#RG[@]} / 2 ))
THREADS=8
CLAIM=$ROLL/logs/claims_${SLURM_JOB_ID}
mkdir -p "$CLAIM"
echo "rollout pairs: $NPAIRS on GPUs [${RG[*]}]; items: $ITEMS"
worker() {
    local w=$1 sim=${RG[$((2 * $1))]} srv=${RG[$((2 * $1 + 1))]}
    local wlog=$ROLL/logs/slurm_combo_${SLURM_JOB_ID}_w$w.log
    for it in $ITEMS; do
        mkdir "$CLAIM/${it//:/_}" 2>/dev/null || continue
        local task=${it%%:*} rest=${it#*:}
        local tag=${rest%%:*} idx=${rest##*:}
        local tmo=${TMO:-2h}; case $task in picking_up_toys|boxing_books_up_for_storage) tmo=200m ;; esac
        echo "[$(date -u +%T)] worker $w (GPUs $sim,$srv): $task $tag scene index $idx" | tee -a "$wlog"
        TASK=$task RUN_TAG=$tag INDICES=$idx SIM_GPU=$sim SRV_GPU=$srv THREADS=$THREADS EPISODE_TIMEOUT=$tmo \
            PORT_BASE=$(( 30000 + (SLURM_JOB_ID % 400) * 50 + w * 10 )) \
            bash "$ROLL/run_shadow.sh" >> "$wlog" 2>&1
        echo "[$(date -u +%T)] worker $w: $it exit $?" | tee -a "$wlog"
    done
}
for w in $(seq 0 $((NPAIRS - 1))); do worker "$w" & sleep 20; done
wait
rm -rf "$LOC"
echo "=== all done $(date -u) ==="
