#!/bin/bash
# Offset validation (frame f <-> raw row f-2), 2 episodes for one task per scene/model family.
cd "$(dirname "$0")/.."
for spec in "3 fridge_petcxr_0" "12 fridge_dszchb_0" "91 fridge_jtqazu_0" "82 bottom_cabinet_jhymlr_0" "72 fridge_jtqazu_0" "86 top_cabinet_lsyzkh_0"; do
  set -- $spec
  ./run_py.sh scripts/check_offset.py $1 2 evidence/offset_check_task$(printf %04d $1).jsonl $2 > logs/offset_check_$1.log 2>&1
done
