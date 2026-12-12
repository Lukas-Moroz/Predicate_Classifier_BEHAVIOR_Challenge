#!/bin/bash
# Print (default) or submit (--submit) the six independent spatial extraction jobs: {base, so400m} x
# {open_hard, inside_v2, toggled_v1}. Run from a KOA LOGIN shell (the dev node has no sbatch).
#
#   bash submit_all.sh                 # print the sbatch commands only
#   bash submit_all.sh --submit        # submit all six (skips any whose feature dir already has DONE.json)
#   bash submit_all.sh --submit base   # only the base-encoder jobs (or: so400m)
#
# Each job writes its own stable feature dir, so all six can run in parallel. Re-running this after a timeout or
# a cancelled job resubmits only the incomplete ones; each resumes from its finished chunks.
set -euo pipefail
SPATIAL=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
SUBMIT=0; ONLY=""
for arg in "$@"; do case "$arg" in --submit) SUBMIT=1 ;; base|so400m) ONLY=$arg ;; *) echo "unknown arg $arg" >&2; exit 2 ;; esac; done

# Feature dirs (tag = <encoder-tag>_<first 16 hex of samples sha256>), checked by CPU_VERIFY.log stage P.
declare -A SHA16=([open_hard]=9fef69e4b599e892 [inside_v2]=c35f132610185082 [toggled_v1]=6ef453ca33781003)
declare -A ETAG=([base]=siglip-base-p16-384 [so400m]=siglip-so400m-p14-384)
# Wall-time requests: ~3x the estimate (SUBMIT.md table); timeouts are safe (resume), only wasteful.
declare -A TIME=([base:open_hard]=02:00:00 [base:inside_v2]=01:30:00 [base:toggled_v1]=00:45:00
                 [so400m:open_hard]=08:00:00 [so400m:inside_v2]=05:00:00 [so400m:toggled_v1]=01:30:00)

cd "$SPATIAL"
for enc in base so400m; do
    [[ -n $ONLY && $enc != "$ONLY" ]] && continue
    for ds in open_hard inside_v2 toggled_v1; do
        fd=$SPATIAL/features/${ETAG[$enc]}_${SHA16[$ds]}
        cmd=(sbatch --job-name="spatial-$enc-$ds" --time="${TIME[$enc:$ds]}" "$SPATIAL/spatial.sbatch" "$enc" "$ds")
        if [[ -s $fd/DONE.json ]]; then echo "# done already: $fd"; continue; fi
        if (( SUBMIT )); then
            if squeue -h -u "$USER" -n "spatial-$enc-$ds" -o %i | grep -q .; then
                echo "# already queued/running: spatial-$enc-$ds"; continue
            fi
            echo "+ ${cmd[*]}"; "${cmd[@]}"
        else
            echo "${cmd[*]}"
        fi
    done
done
