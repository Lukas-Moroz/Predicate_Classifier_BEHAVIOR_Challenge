#!/bin/bash
# Queue the 3-round chain from a KOA login shell:
#   bash submit_chain.sh            # submit
#   bash submit_chain.sh --print    # only print the commands
# Any previous chain state is MOVED (not deleted) to state_archive/<timestamp>/.
set -euo pipefail
CHAIN_DIR=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/chain
ROUNDS=${MAX_ROUNDS:-3}
cd "$CHAIN_DIR"
if [[ ${1:-} == --print ]]; then
    echo "j1=\$(sbatch --parsable chain.sbatch 1)"
    for r in $(seq 2 "$ROUNDS"); do echo "j$r=\$(sbatch --parsable --dependency=afterany:\$j$((r-1)) chain.sbatch $r)"; done
    exit 0
fi
if [[ -d state && -n "$(ls -A state 2>/dev/null)" ]] || [[ -s STATUS.md ]]; then
    a=state_archive/$(date +%Y%m%d-%H%M%S); mkdir -p "$a"
    [[ -d state ]] && mv state "$a/"; [[ -s STATUS.md ]] && mv STATUS.md "$a/"
    echo "archived previous chain state to $a"
fi
mkdir -p state logs
prev=$(sbatch --parsable chain.sbatch 1); prev=${prev%%;*}; echo "round 1: job $prev"
for r in $(seq 2 "$ROUNDS"); do
    prev=$(sbatch --parsable --dependency=afterany:"$prev" chain.sbatch "$r"); prev=${prev%%;*}; echo "round $r: job $prev"
done
echo "# $(date '+%F %T') chain submitted, $ROUNDS rounds" >> STATUS.md
echo "watch: squeue -u \$USER -n verifier-v2-chain ; cat $CHAIN_DIR/STATUS.md ; ls $CHAIN_DIR/logs"
