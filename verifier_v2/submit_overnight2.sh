#!/bin/bash
# Overnight batch #2. Run once from a KOA login shell:  bash submit_overnight2.sh
# Sections marked TODO are filled in when the subagents report. Does not dedupe against the queue.
V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2; R=$V/rollout
gsub() { sbatch --parsable --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --parsable --partition=gpu,kill-shared "$@" || echo "FAILED"; }
id() { echo "${1%%;*}"; }

# 1. open_v2 LOTO again (15705515 was OOM-killed): 4 workers x 3 threads, 64G, resumable
cd $V/model/experiments/open_v2_loto
echo "open_v2 LOTO: $(sbatch --parsable --cpus-per-task=12 --mem=64G --time=20:00:00 --export=ALL,WORKERS=4 loto_cpu.sbatch)"

# 2. Fine-tuning experiment (window E): CPU cache + CPU baselines -> GPU smoke -> GPU 8-run training array
cd $V/model/experiments/finetune
cache=$(id $(sbatch --parsable cache_cpu.sbatch)); base=$(id $(sbatch --parsable baseline_cpu.sbatch))
smoke=$(id $(sbatch --parsable --dependency=afterok:${cache}:${base} smoke_gpu.sbatch))
train=$(id $(sbatch --parsable --dependency=afterok:${smoke} train_gpu.sbatch))
echo "finetune: cache=$cache base=$base smoke=$smoke train=$train"

# 3. Repeat rollouts (only if submit_night.sh was NOT already run)
if [[ ! -d $R/runs/turning_on_radio_sel5 && "${SKIP_NIGHT:-0}" != 1 ]]; then bash $V/submit_night.sh; fi

# TODO 4. ontop_v2 features -> ontop LOTO
# TODO 5. rollout scoring chain for new runs
# TODO 6. held-object state (if a GPU replay is needed)

squeue -u $USER -o "%.10i %.9P %.18j %.3t %.9M %R" | head -50
