#!/usr/bin/env bash
set -euo pipefail
unset APPTAINER_BIND SINGULARITY_BIND
cd "$(dirname "$0")"
command -v apptainer >/dev/null || module load tools/Singularity/latest
export OPEN_V3_EPISODES=20
tasks=(2 3 8 12 17 24 25 40 41 43 45 46 47 48 49 50 51 62 64 67 70 72 91 95 14 33)
case "$1" in
  fetch)
    for t in "${tasks[@]}"; do
      [[ -f raw/task-$t.done ]] && continue
      bash run_py.sh scripts/fetch_task.py "$t" >> "logs/fetch-$t.log" 2>&1
      touch "raw/task-$t.done"
    done ;;
  build)
    t=${tasks[${SLURM_ARRAY_TASK_ID:?}]}
    [[ -f raw/task-$t.done ]]
    shopt -s nullglob
    files=(raw/rawdata/task-$(printf '%04d' "$t")/*.hdf5)
    (( ${#files[@]} > 0 ))
    for f in "${files[@]}"; do
      id=${f##*/episode_}
      output=states/${id%.hdf5}.npz
      [[ -s $output ]] && continue
      bash run_py.sh scripts/extract_states.py "$f" "$output.tmp.npz"
      mv "$output.tmp.npz" "$output"
    done
    cand=work/cand_task$t.parquet
    depth=work/depth_task${t}_all.parquet
    if [[ ! -s $cand ]]; then
      bash run_py.sh scripts/build_candidates.py "$cand.tmp" "$t"
      mv "$cand.tmp" "$cand"
    fi
    if [[ ! -s $depth ]]; then
      episodes=$(bash run_py.sh -c 'import pandas as p,sys; print(",".join(map(str, sorted(p.read_parquet(sys.argv[1], columns=["episode_id"]).episode_id.unique()))))' "$cand")
      [[ -n $episodes ]]
      bash run_py.sh scripts/occlusion_depth.py "$cand" "$t" "$depth.tmp" "$episodes"
      mv "$depth.tmp" "$depth"
    fi ;;
  assemble)
    [[ ! -f work/READY ]] || exit 0
    for t in "${tasks[@]}"; do
      [[ -s work/cand_task$t.parquet && -s work/depth_task${t}_all.parquet ]]
    done
    bash run_py.sh scripts/assemble_v3.py
    bash run_py.sh -c 'import pandas as p; s=p.read_parquet("work/samples_v3.parquet"); assert not s.task_id.isin([11,23,52,76,79,82,83,84,85,86,87,88,89,96]).any(); assert not (s.split=="test_heldout_task").any(); assert s.sample_id.is_unique'
    sha256sum work/samples_v3.parquet work/samples_extra.parquet > work/dataset.sha256
    touch work/READY ;;
  *) exit 2 ;;
esac
