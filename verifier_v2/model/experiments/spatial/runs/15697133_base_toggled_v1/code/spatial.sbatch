#!/bin/bash
# PROTOCOL_V3 experiment 2 (spatial) -- GPU feature extraction, ONE job per (encoder, dataset).
# Usage from a KOA login shell (see SUBMIT.md / submit_all.sh, which also set --job-name and --time):
#
#   sbatch spatial.sbatch base   open_hard      # base | so400m  x  open_hard | inside_v2 | toggled_v1
#
# Optional env (sbatch --export=ALL,VAR=...): EXTRACT_ARGS ("--stride 2" | "--max-per-split N" | "--fp16-autocast"),
# BATCH, WORKERS, DETERMINISM=warn.
# Resources: 1x Quadro RTX 5000 16 GiB. base fp32 batch 64 measured at 58.7 img/s in v1/v2 jobs (GPU-bound);
# so400m fp32 batch 32 (~5.9x the FLOPs; estimate ~10 img/s) -- see SUBMIT.md for the memory estimate. 8 CPUs =
# 6 decode workers + main. 32G RAM: so400m fp32 weights 3.5 GB + workers + page cache for the memmaps.
# --requeue + resumable chunks: a kill-shared preemption restarts the job in runs/<JOBID>_<enc>_<ds>_restart<N>/ and
# finished chunks are skipped. A timed-out job is NOT requeued by Slurm: resubmit the same command (it resumes).
#SBATCH --job-name=spatial
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial/runs/slurm-%x-%j.log
set -euo pipefail
# Bind variables inherited from the login shell (sbatch exports the env) would add host binds inside apptainer.
unset APPTAINER_BIND SINGULARITY_BIND
SPATIAL=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
JOB=${SLURM_JOB_ID:?submit with sbatch}
ENCODER=${1:?usage: sbatch spatial.sbatch base|so400m open_hard|inside_v2|toggled_v1}
DATASET=${2:?usage: sbatch spatial.sbatch base|so400m open_hard|inside_v2|toggled_v1}
RESTART=${SLURM_RESTART_COUNT:-0}
export RUN_DIR=$SPATIAL/runs/${JOB}_${ENCODER}_$(basename "${DATASET%.parquet}")$([[ $RESTART -gt 0 ]] && echo "_restart$RESTART")
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
echo "job $JOB encoder $ENCODER dataset $DATASET restart $RESTART on $(hostname) run_dir=$RUN_DIR"
exec bash "$SPATIAL/spatial_pipeline.sh" "$ENCODER" "$DATASET"
