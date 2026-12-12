#!/bin/bash
# Parallel fetch of every new task (idempotent; symlinks files already present in sibling folders).
# Usage: bash scripts/fetch_all_new.sh [P]
cd "$(dirname "$0")/.."
printf "%s\n" 3 40 49 51 12 17 41 43 45 46 47 48 24 50 62 64 82 83 86 72 91 95 | xargs -P ${1:-6} -I{} bash -c "./run_py.sh scripts/fetch_task.py {} > logs/fetch_task_{}.log 2>&1"
