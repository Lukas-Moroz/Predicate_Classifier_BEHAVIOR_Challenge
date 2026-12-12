"""SCORES_V3-style report for the so400m GC head on a rollout table, paired against the v3_joint base head. EXPLORATORY.
  bash ../pyrun.sh spatial_so400m/report_so400m.py --base scores/oracle_v2_v3joint_thrv2 \
      --so400m spatial_so400m/scores/oracle_v2_so400mGC_thrv2 spatial_so400m/scores/oracle_v2_so400mGC_thrpooled \
      --out spatial_so400m/SCORES_SO400M_oracle_v2.md      (paths relative to rollout_eval/)"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from report_v3 import auroc, frames, md, pooled  # noqa: E402


def latch_fc(sd):
    epa = json.loads((Path(sd) / "per_episode_atom.json").read_text())
    E = pd.DataFrame([dict(run=r["run"], pos=r["n_pos"], fc=r["latch"]["3:0.5"]["false_completion"]) for r in epa])
    return int(E.fc.sum()), int((E.pos == 0).sum()), len(E)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True); ap.add_argument("--so400m", nargs="+", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    b = frames(a.base)
    L = ["# Rollouts scored with the M2-selected so400m GC head vs the v3_joint base head -- EXPLORATORY\n",
         "so400m head: siglip-so400m-p14-384 GC_mlp64_do0.5_wd0.01_ep20 refit on all non-held-out pool rows (spatial_so400m/README.md). "
         "Base: v3_joint A_mlp256 pool head, rule-v2 thresholds. Same table, same visible frames (paired by sample_id). "
         "Rollout/shadow numbers are exploratory (PROTOCOL_V3). Frames are JPEG; training was mp4.\n"]
    for sd in a.so400m:
        meta = json.loads((Path(sd) / "meta.json").read_text())
        s = frames(sd)
        m = b.merge(s[["sample_id", "logit", "pred"]], on="sample_id", suffixes=("_base", "_so4"))
        rows = []
        for k, g in m.groupby(["task_name", "predicate"]):
            y = g.label.to_numpy(); neg, pos = y == 0, y == 1
            rows.append(dict(task_name=k[0], predicate=k[1], paired_frames=len(g), pos=int(pos.sum()), episodes=g.episode.nunique(),
                             AUROC_base=auroc(y, g.logit_base), AUROC_so400m=auroc(y, g.logit_so4),
                             FPR_base=g.pred_base[neg].mean() if neg.any() else np.nan, FPR_so400m=g.pred_so4[neg].mean() if neg.any() else np.nan,
                             TPR_base=g.pred_base[pos].mean() if pos.any() else np.nan, TPR_so400m=g.pred_so4[pos].mean() if pos.any() else np.nan))
        fcb, fcs = latch_fc(a.base), latch_fc(sd)
        L += [f"## {sd}\n", f"Thresholds (logit): {json.dumps({k: round(v, 3) for k, v in meta['thresholds_logit'].items()})}; "
              f"paired visible frames {len(m)} (base {len(b)}, so400m {len(s)}).\n",
              "### Paired per (task, predicate)\n", md(pd.DataFrame(rows)), "",
              "### so400m per run\n", md(pooled(s, ["run", "predicate"])), "",
              f"Latch 3:0.5 false completions (atom-episodes whose truth is never on): base {fcb[0]}, so400m {fcs[0]} "
              f"(of {fcs[2]} atom-episodes, {fcs[1]} all-negative).\n"]
    L += ["## Limits\n", "- Exploratory; thresholds from the non-held-out LOTO pool (pooled-OOF or rule v2), not tuned on rollouts.",
          "- Few radio positives (1 terminating frame per success); AUROC unstable there.",
          "- JPEG (rollouts) vs mp4 (training) domain gap: see logs/verify_parity.log (JPEG-q90 cosine on training frames)."]
    Path(a.out).write_text("\n".join(L) + "\n"); print(a.out)


if __name__ == "__main__":
    main()
