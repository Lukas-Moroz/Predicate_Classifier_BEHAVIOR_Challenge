#!/bin/bash
# verifier_v2 shared OPEN verifier: ONE GPU job = CUDA smoke -> extract_features -> train -> evaluate.
#
#   sbatch train.sbatch                                  # default: ../data/samples.parquet
#   sbatch train.sbatch /abs/path/to/dev_samples.parquet # fallback (pilot task 0008 only)
#
# Resources (justification, see SUBMIT.md): 1x Quadro RTX 5000 16 GiB is ample for frozen SigLIP-base fp32
# inference (~0.8 GB weights) + a 2304->256->1 head. 8 CPUs feed PyAV HEVC decode (multi-threaded) and the
# image processor. 32G RAM: features (N x 768 fp32 ~ 3 KB/row; 100k rows ~ 0.3 GB) + decoded 720p frames +
# model; ample headroom. 3h: decode+encode of <=100k crops at >=30 img/s is <1h; heads take minutes; the rest
# is margin for slow Lustre reads and a larger-than-expected samples table.
#SBATCH --job-name=verifier-v2-open
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/runs/slurm-%x-%j.log
set -euo pipefail
MODEL_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
JOB=${SLURM_JOB_ID:?submit with sbatch}
export SAMPLES=${1:-$MODEL_DIR/../data/samples.parquet}
export RUN_DIR=$MODEL_DIR/runs/$JOB
export DEVICE=cuda
export SUBSET=0
export THREADS=${SLURM_CPUS_PER_TASK:-8}
export DETERMINISM=${DETERMINISM:-strict}
echo "job $JOB on $(hostname) samples=$SAMPLES run_dir=$RUN_DIR"
exec bash "$MODEL_DIR/run_pipeline.sh"
