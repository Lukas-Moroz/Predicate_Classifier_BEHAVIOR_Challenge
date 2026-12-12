#!/bin/bash
# finetune_v2: one command from a KOA login shell:  bash submit.sh
# (A) open_hard fine-tune: cache (CPU) + baselines (CPU array) -> smoke (GPU) -> train array 0-4 (GPU)
# (B) final open_v2 refit: heads (CPU) -> smoke+refit (GPU). The held-out evaluation is NOT submitted here (see heldout_gpu.sbatch).
E=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune_v2
cd "$E" || exit 1
gsub() { sbatch --parsable --partition=gpu,kill-shared --account=uh "$@" 2>/dev/null || sbatch --parsable --partition=gpu,kill-shared "$@"; }
id() { echo "${1%%;*}"; }
cache=$(id "$(sbatch --parsable cache_cpu.sbatch)"); base=$(id "$(sbatch --parsable baseline_cpu.sbatch)")
smoke=$(id "$(gsub --dependency=afterok:${cache}:${base} smoke_gpu.sbatch)")
train=$(id "$(gsub --dependency=afterok:${smoke} train_gpu.sbatch)")
echo "(A) open_hard: cache=$cache baseline=$base smoke=$smoke train=$train"
head=$(id "$(sbatch --parsable refit_head_cpu.sbatch)")
refit=$(id "$(gsub --dependency=afterok:${head} refit_train_gpu.sbatch)")
echo "(B) refit: head=$head refit=$refit"
for v in cache base smoke train head refit; do [[ -n ${!v} ]] || echo "FAILED to submit: $v"; done
squeue -u "$USER" -n ft2-cache,ft2-baseline,ft2-smoke,ft2-train,ft2-refit-head,ft2-refit -o "%.10i %.9P %.16j %.3t %.9M %R"
