#!/bin/bash
# Re-run option-aware rescoring for sortcoll with all ground options (goalopts.expand_options), then arms.
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score; V=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2
module load tools/Singularity/latest >/dev/null 2>&1; source $V/encoder/env.sh; cd /tmp
P() { apptainer exec --bind /mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz "${ENCODER_APPTAINER_ARGS[@]}" "$ENCODER_SIF" "$ENCODER_PYTHON" -B "$@"; }
for d in so400m base controls; do
  [ -e $S/scored/sortcoll_${d}_optall ] || P $S/rescore_options.py --scored $S/scored/sortcoll_$d --out $S/scored/sortcoll_${d}_optall
done
P - <<'PY'
import pandas as pd
S = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score/scored/"
d = pd.read_parquet(S + "sortcoll_so400m_optall/episodes.parquet")
d["q_eval_check"] = d.q_truth_endonly.where(~d.success.astype(bool), 1.0)
bad = d[(d.q_eval_check - d.q_true).abs() > 1e-9]
print("options per task", d.groupby("task").n_options.agg(["min", "max"]).to_dict())
print("episodes where max over rebuilt options of sim-truth end share != evaluator q_true:", len(bad))
print(bad[["episode", "q_true", "q_truth_endonly", "success"]].head(10).to_string())
PY
for d in so400m base controls; do P $S/bok_analysis.py --scored $S/scored/sortcoll_${d}_optall --out $S/results/SORTCOLL_${d}_20261209.md > /dev/null; done
echo done
