#!/bin/bash
# verifier_v2/grounding -- open-vocabulary detector over ALL rows of open_hard, inside_v2, toggled_v1 (GPU).
# Submit from a KOA login shell (see SUBMIT.md):
#   sbatch detect.sbatch                                   # all three datasets, one job
#   sbatch --export=ALL,DATASETS=open_hard detect.sbatch   # one dataset per job (they share nothing; can run in parallel)
# Resumable: per-dataset caches live in grounding/cache/<detector>_<rev8>/<dataset>/chunks; finished chunks are
# skipped after a kill-shared preemption (--requeue) or a resubmission. Detector-crop tables go to
# grounding/detector_sets/<detector>_<rev8>/<dataset>/ and are never overwritten.
# Resources: RTX 5000 16 GiB is ample for OWLv2-B/16 @960 px fp32 inference at batch 8 (~3-4 GB). 8 CPUs = 6
# decode+preprocess workers (OWLv2 preprocessing ~0.3 s/frame/core) + main. 32G RAM. Time: 84,146 unique frames
# in total (open_hard 56,469; inside_v2 24,163; toggled_v1 9,905) at an ESTIMATED 5-10 frames/s -> 2.5-5 h; 12 h
# limit for margin (rerun the same command if it still times out: it resumes).
#SBATCH --job-name=vv2-grounding
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding/runs/slurm-%x-%j.log
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
G=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/grounding
JOB=${SLURM_JOB_ID:?submit with sbatch}
RESTART=${SLURM_RESTART_COUNT:-0}
export RUN_DIR=$G/runs/${JOB}$([[ $RESTART -gt 0 ]] && echo "_restart$RESTART")
export DEVICE=cuda
echo "job $JOB restart $RESTART on $(hostname) datasets='${DATASETS:-all}' detector=${DETECTOR_NAME:-default} run_dir=$RUN_DIR"
exec bash "$G/run_detect.sh"
