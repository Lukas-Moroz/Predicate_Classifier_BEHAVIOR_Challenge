#!/bin/bash
# One line per fact; the monitor on the laptop reports lines that are new since its last poll.
R=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/rollout/runs
# terminal job states of this project (array elements included)
sacct -u lmoroz -S 2026-12-07T00:00 -n -P -o JobID,JobName,State,NodeList 2>/dev/null \
  | grep -E "\|(lunch|toys|trash|bestofk|inside|bok_|shadow|sorting|collecting)" | grep -vE "\.(batch|extern)" \
  | awk -F"|" "\$3!~/RUNNING|PENDING|REQUEUED/ {print \"JOB \"\$1\" \"\$2\" \"\$3\" \"\$4}"
# ece605 job start
squeue -j 15812603 -h -o "ECE605 %T %N" 2>/dev/null
# problems in rollout runner logs
for f in $R/*_att*/logs/runner.log $R/*_pilot/logs/runner.log; do
  t=$(basename $(dirname $(dirname $f)))
  grep -hE "sim exit killed|FATAL|SAFETY STOP|STILL MISSING|server did not start" $f | sed "s/^/PROBLEM $t /"
done
# finished episodes per run (count only)
for d in $R/*_att* $R/*_pilot; do echo "DONE $(basename $d) $(ls $d/shadow/*/DONE 2>/dev/null | wc -l)"; done
