#!/bin/bash
# extract_one.sh RAW.hdf5 : state npz for one episode (idempotent). Run from data_open_v2/.
f=$1; b=$(basename $f .hdf5); o=states/${b#episode_}.npz
[ -s $o ] && exit 0
./run_py.sh scripts/extract_states.py $f $o > logs/extract_${b#episode_}.log 2>&1 || { echo FAIL $f; rm -f $o; }
