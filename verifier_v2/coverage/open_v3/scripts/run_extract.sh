#!/bin/bash
# Extract per-row state for every downloaded raw hdf5 (P parallel). Usage: run_extract.sh [P]
cd "$(dirname "$0")/.."
ls raw/rawdata/task-*/*.hdf5 | xargs -P ${1:-6} -n1 bash scripts/extract_one.sh
