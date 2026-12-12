#!/bin/bash
# (B) ONE-TIME held-out evaluation (OPEN, open_v2 held-out tasks). NOT part of submit.sh. Submit ONLY after the owner decides, with:
#   sbatch --export=ALL,HELDOUT_CONFIRM=yes heldout_gpu.sbatch
# refit.py refuses without --i-confirm-heldout and refuses a second run (results/heldout exists, HELDOUT_USED marker).
#SBATCH --job-name=ft2-heldout
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2/logs/slurm-%x-%j.log
set -uo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2; mkdir -p logs
[[ ${HELDOUT_CONFIRM:-no} == yes ]] || { echo "refusing: submit with --export=ALL,HELDOUT_CONFIRM=yes"; exit 6; }
export NV=1 OMP_NUM_THREADS=4
bash pyrun.sh refit.py heldout --i-confirm-heldout --device cuda --amp on --workers 4 || exit $?
echo "HELDOUT_DONE $(date -Is)"
