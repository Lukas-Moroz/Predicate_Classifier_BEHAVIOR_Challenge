#!/bin/bash
# Phase 1, step 1 (run on a node WITH internet, e.g. the KOA login node or this OnDemand node; not a compute job):
# fetch up to 20 episodes/task for all 30 OPEN tasks at pinned HF revisions. Idempotent; files already present in
# verifier_v2/{data,data_open_v2,data_relational,data_state}/raw are symlinked, not re-downloaded. ~100 GB, ~1-2 h.
#   bash /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/coverage/open_v3/fetch_all.sh [P]
cd "$(dirname "$0")"
export OPEN_V3_EPISODES=${OPEN_V3_EPISODES:-20}
printf "%s\n" 2 3 8 11 12 17 24 25 40 41 43 45 46 47 48 49 50 51 62 64 67 70 72 82 83 86 91 95 14 33 | \
  xargs -P ${1:-6} -I{} bash -c "./run_py.sh scripts/fetch_task.py {} > logs/fetch_task_{}.log 2>&1 || echo FAIL {}"
grep -L " ok " logs/fetch_task_*.log && echo "^ incomplete fetches above: rerun this script" || echo "all fetched"
