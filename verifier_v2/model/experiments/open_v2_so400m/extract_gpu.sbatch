#!/bin/bash
# open_v2_so400m GPU feature extraction: so400m SigLIP, model/extract_features.py (same code as the base open_v2 features
# 868c803f10b2c2c1), fp32, all 389,898 rows of train_sets/open_v2. ~9.8 img/s measured for so400m fp32 batch 32 on the
# RTX 5000 (spatial job 15697134) -> ~11.1 GPU-h; 16 h requested. Resumable chunks: a timeout/preemption -> resubmit, it continues.
#SBATCH --job-name=ov2-so400m-extract
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=16:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_so400m/logs/slurm-%x-%j.log
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
EXP=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/open_v2_so400m
JOB=${SLURM_JOB_ID:?submit with sbatch}
RESTART=${SLURM_RESTART_COUNT:-0}
export SAMPLES=$EXP/../../../train_sets/open_v2/samples.parquet
export RUN_DIR=$EXP/runs/${JOB}_extract$([[ $RESTART -gt 0 ]] && echo "_restart$RESTART")
export DEVICE=cuda SUBSET=0 THREADS=${SLURM_CPUS_PER_TASK:-8}
echo "job $JOB restart $RESTART on $(hostname) run_dir=$RUN_DIR"
exec bash "$EXP/pipeline_so400m.sh" extract
