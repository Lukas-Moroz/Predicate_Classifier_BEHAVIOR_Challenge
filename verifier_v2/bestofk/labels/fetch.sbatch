#!/bin/bash
#SBATCH --partition=sandbox
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=03:00:00
#SBATCH --job-name=inside_fetch
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/labels/logs/%x_%j.out
# Download pinned recordings + published observations for INSIDE tasks (existing fetch_inside_tasks.py, unchanged).
# Usage: sbatch fetch.sbatch <task> [<task> ...]   (EPISODES env, default 10)
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/labels
bash /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/labels/run_cpu.sh /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/labels/fetch_here.py "$@" --episodes ${EPISODES:-10}
