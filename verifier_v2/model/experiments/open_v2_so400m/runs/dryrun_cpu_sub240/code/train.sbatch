#!/bin/bash
# verifier_v2 shared OPEN verifier -- GPU job.  Usage (from the model/ dir on a KOA login node):
#
#   sbatch train.sbatch extract [SAMPLES]   # CUDA smoke -> chunked/resumable SigLIP features (stable feature dir)
#   sbatch train.sbatch train   [SAMPLES]   # heads-only CUDA smoke -> train heads -> evaluate (reads cached features)
#   sbatch train.sbatch all     [SAMPLES]   # both in one job
#
# SAMPLES defaults to ../data/samples.parquet; the fallback is ./dev_samples.parquet (pilot task 0008 only).
# Optional env (pass with sbatch --export=ALL,VAR=...): EXTRACT_ARGS="--stride 2" | "--max-per-split N",
# EPOCHS, BATCH, WORKERS, DETERMINISM=warn, BOOTSTRAP.
#
# Resources (see SUBMIT.md): 1x Quadro RTX 5000 16 GiB is ample for frozen SigLIP-base fp32 inference
# (~0.8 GB weights, batch 64 at 384 px) + a 2304->256->1 head. 8 CPUs = 6 PyAV decode/preprocess workers + main
# process (CPU-measured 161 crops/s with 6 workers on the real data). 32G RAM: 6 workers x ~0.5 GB + model +
# 95k x 768 fp32 features (0.3 GB) with wide headroom. 3h: expected extract ~0.5-1 h for 94,753 crops (GPU-bound
# at an estimated 40-80 img/s), train+evaluate < 20 min; the rest is margin. --requeue + resumable chunks: a
# kill-shared preemption restarts the job and finished feature chunks are skipped.
#SBATCH --job-name=verifier-v2-open
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/runs/slurm-%x-%j.log
set -euo pipefail
MODEL_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
JOB=${SLURM_JOB_ID:?submit with sbatch}
MODE=${1:?usage: sbatch train.sbatch extract|train|all [SAMPLES]}
export SAMPLES=${2:-$MODEL_DIR/../data/samples.parquet}
RESTART=${SLURM_RESTART_COUNT:-0}
export RUN_DIR=$MODEL_DIR/runs/${JOB}_${MODE}$([[ $RESTART -gt 0 ]] && echo "_restart$RESTART")
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
echo "job $JOB mode $MODE restart $RESTART on $(hostname) samples=$SAMPLES run_dir=$RUN_DIR"
exec bash "$MODEL_DIR/run_pipeline.sh" "$MODE"
