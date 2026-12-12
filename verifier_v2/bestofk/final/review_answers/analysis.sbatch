#!/bin/bash
#SBATCH --account=uh
#SBATCH --partition=sandbox
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=01:00:00
#SBATCH --job-name=bok_review
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/final/review_answers/analysis_%j.out
# EXPLORATORY review analysis; reads frozen inputs, writes only to review_answers/
R=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/final/review_answers
cd /tmp
for p in ${PARTS:-q2 q5 q7 q9 q10 q12 q14 q15}; do echo "=== part $p"; bash $R/py.sh $R/analysis.py --part $p > /dev/null 2>$R/err_$p.log && echo ok $p || { echo FAIL $p; tail -5 $R/err_$p.log; }; done
