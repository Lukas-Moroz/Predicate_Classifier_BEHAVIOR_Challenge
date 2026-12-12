# KOA GPU preflight

This job checks GPU access and the existing container's Python environment. It imports BDDL and OmniGibson and runs a small CUDA tensor operation. It does not launch Isaac Sim, replay demonstrations, generate labels, or train a model.

## Checkout and allocation

The job uses `/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing` on branch `lukas-predicate-classifier`. At preparation time HEAD was `c26ec0574f82f38fe016d60fbcb9a72b68f0e3d3`. The index and tracked working tree had no changes. The existing `predicate_classifier/` tree was untracked. The batch job records Git status and HEAD and checks the repository root and branch.

KOA's [GPU request guide](https://uhawaii.atlassian.net/wiki/spaces/HPC/pages/430407800/How%2Bto%2BRequest%2BGPUs%2Bon%2BKoa) lists `NV-RTX5000` as a GPU resource on `kill-shared`. The request is one full GPU via `--gres=gpu:NV-RTX5000:1`. The existing [KOA job configuration](/mnt/lustre/koa/scratch/lmoroz/og/run_pairs.sbatch) and [job 14918018 log](/mnt/lustre/koa/scratch/lmoroz/og/out/slurm_pi05_radio_abl_14918018.out) confirm this GPU type on the `gpu` partition. The preflight requests 2 CPUs, 8 GiB of RAM, and 15 minutes for imports and a CUDA allocation. Live capacity and the user account's entitlement to `kill-shared` still need to be checked from an authenticated login.

## Submit from an authenticated KOA login shell

```bash
cd /mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing
sinfo -N -p kill-shared -o '%P %N %G %t'
sbatch --test-only predicate_classifier/gpu_preflight/preflight.sbatch
sbatch predicate_classifier/gpu_preflight/preflight.sbatch
```

Run the last command after the scheduler accepts the test request. The actual submission returns `Submitted batch job <job-id>`.

The combined standard output and error log is `predicate_classifier/gpu_preflight/predicate-preflight-<job-id>.log`. The image metadata is saved to `predicate_classifier/gpu_preflight/runs/<job-id>/image-inspect.json`. The job's isolated home, cache, and temporary files are also under that run directory on Lustre.

## Expected successful output

The log begins with the job, node, partition, Git status, SIF path, and `nvidia-smi` driver, CUDA, and GPU memory details. A successful container check ends with lines like these.

```text
Python 3.11.16 | /opt/conda/envs/behavior/bin/python
BDDL | /behavior-src/bddl3/bddl/__init__.py
OmniGibson 3.9.3 | /behavior-src/OmniGibson/omnigibson/__init__.py
SIF source https://github.com/StanfordVL/BEHAVIOR-1K | commit 6cbf70b075816096e9be53958780769f3264d25d
SIF version 3.9.3 | Isaac Sim 5.1.0.0
PyTorch 2.7.0+cu128 | /opt/conda/envs/behavior/lib/python3.11/site-packages/torch/__init__.py | CUDA build 12.8
torch.cuda.is_available(): True
CUDA devices visible to PyTorch: 1
GPU Quadro RTX 5000 | VRAM <detected GiB>
CUDA tensor operation passed
Preflight passed. Replay compatibility with OmniGibson 3.8.0 recordings remains unverified.
```

## Unresolved blockers
The batch script passed `bash -n`. A container-only check on the desktop imported Python, BDDL, OmniGibson, and PyTorch and reached the expected CUDA-unavailable exit. The nested desktop container rejected the NVIDIA bind with a fakeroot mount error. The batch job retains `--nv` for execution on a KOA GPU node.

- The current desktop allocation is on `sandbox` without an NVIDIA device or Slurm client. Noninteractive SSH to the KOA login host returned `Permission denied (keyboard-interactive)`. The job has no submission ID and the GPU execution path remains unverified.
- The SIF at `/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif` is OmniGibson `3.9.3`, image source commit `6cbf70b075816096e9be53958780769f3264d25d`. The new 50-task cohort reports `3.8.0` without usable recording commit hashes. A successful environment check leaves state restoration and asset parity unresolved. Ground-truth replay requires a compatible pinned runtime and validation of synchronization, contacts, and pose drift. [Recording inventory](../grasp_marker_inventory/RESEARCH_FINDINGS.md)
