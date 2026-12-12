#!/bin/bash
#SBATCH --job-name=predicate-preflight
#SBATCH --partition=kill-shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:NV-RTX5000:1
#SBATCH --time=00:15:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --chdir=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing
#SBATCH --output=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/gpu_preflight/%x-%j.log

set -euo pipefail

repo=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing
sim_root=/mnt/lustre/koa/scratch/lmoroz/og
image="$sim_root/behavior.sif"
assets="$sim_root/data"
run_dir="$repo/predicate_classifier/gpu_preflight/runs/${SLURM_JOB_ID:?Run through sbatch}"

printf 'Job %s | node %s | partition %s | started %s\n' \
    "$SLURM_JOB_ID" "$(hostname)" "$SLURM_JOB_PARTITION" "$(date -u +%FT%TZ)"
git -C "$repo" status --short --branch --untracked-files=normal
printf 'Repository: %s\nCommit: %s\n' "$repo" "$(git -C "$repo" rev-parse HEAD)"
[[ $(git -C "$repo" rev-parse --show-toplevel) == "$repo" ]]
[[ $(git -C "$repo" branch --show-current) == lukas-predicate-classifier ]]

[[ -f $image && -r $image ]] || { echo "Unreadable SIF: $image" >&2; exit 1; }
[[ -d $assets && -r $assets && -x $assets ]] || { echo "Inaccessible assets: $assets" >&2; exit 1; }
printf 'SIF: %s\nAssets: %s\nCUDA_VISIBLE_DEVICES: %s\n' \
    "$image" "$assets" "${CUDA_VISIBLE_DEVICES:-unset}"
stat -c 'SIF size: %s bytes | modified: %y' "$image"
nvidia-smi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv

if ! command -v apptainer >/dev/null 2>&1; then
    module load tools/Singularity/latest
fi
apptainer --version
mkdir -p "$run_dir"/{home,tmp,cache}
export APPTAINER_CACHEDIR="$run_dir/cache" APPTAINER_TMPDIR="$run_dir/tmp"
apptainer inspect --json "$image" > "$run_dir/image-inspect.json"

container_args=(--nv --cleanenv --home "$run_dir/home" --pwd /preflight
    --bind "$assets:/data:ro" --bind "$run_dir:/preflight"
    --env OMNIGIBSON_HEADLESS=1 --env TMPDIR=/preflight/tmp)
if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then
    container_args+=(--env "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES")
fi

apptainer exec "${container_args[@]}" "$image" /opt/conda/envs/behavior/bin/python -EsBu - <<'PY'
import importlib.metadata
import json
import sys
from pathlib import Path

import bddl
import omnigibson
import torch

labels = json.loads(Path("/preflight/image-inspect.json").read_text())["data"]["attributes"]["labels"]
image_version = labels["org.opencontainers.image.version"]
image_commit = labels["org.opencontainers.image.revision"]
print(f"Python {sys.version.split()[0]} | {sys.executable}")
print(f"BDDL | {bddl.__file__}")
print(f"OmniGibson {omnigibson.__version__} | {omnigibson.__file__}")
print(f"SIF source {labels['org.opencontainers.image.source']} | commit {image_commit}")
print(f"SIF version {image_version} | Isaac Sim {importlib.metadata.version('isaacsim')}")
print(f"PyTorch {torch.__version__} | {torch.__file__} | CUDA build {torch.version.cuda}")
if (image_version, image_commit, omnigibson.__version__) != (
    "3.9.3",
    "6cbf70b075816096e9be53958780769f3264d25d",
    "3.9.3",
):
    raise SystemExit("Unexpected simulator image or import version")
available = torch.cuda.is_available()
print(f"torch.cuda.is_available(): {available}")
if not available:
    raise SystemExit("CUDA unavailable inside Apptainer")
count = torch.cuda.device_count()
print(f"CUDA devices visible to PyTorch: {count}")
if count != 1:
    raise SystemExit(f"Expected one CUDA device, found {count}")
gpu = torch.cuda.get_device_properties(0)
print(f"GPU {gpu.name} | VRAM {gpu.total_memory / 2**30:.2f} GiB")
torch.ones(1, device="cuda").add_(1)
torch.cuda.synchronize()
print("CUDA tensor operation passed")
print("Preflight passed. Replay compatibility with OmniGibson 3.8.0 recordings remains unverified.")
PY
