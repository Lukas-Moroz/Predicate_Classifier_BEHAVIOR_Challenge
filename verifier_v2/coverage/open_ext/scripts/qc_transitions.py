"""QC: every OPEN flip of every task target must fall inside (+-3 frames of) an annotated skill of the matching kind
(closed->open inside an 'open ...' skill, open->closed inside a 'close ...' skill). Mirrors the pilot's label_qc check.
Usage: qc_transitions.py OUT.csv"""
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from build_candidates import limits_table, open_eval, resolve_targets  # noqa: E402
from common import STATE_OFFSET, TASKS, episodes, load_state  # noqa: E402


def main(out):
    lim = limits_table()
    rec = []
    for task in TASKS:
        for _, ep in episodes(task, 10 if task == 8 else 8).iterrows():
            z, meta = load_state(ep.state_path)
            ann = json.load(open(ep.ann_path))
            spans = []
            for s in ann["skill_annotation"]:
                fd = s["frame_duration"]
                for a, b in (fd if isinstance(fd[0], list) else [fd]):
                    spans.append(("|".join(s["skill_description"]), a, b))
            for o in set().union(*resolve_targets(ann, meta).values()):
                a = meta["init_info"][o]
                op, frac = open_eval(z[f"joint_pos/{o}"].astype(np.float64), lim[a["model"]], np.array(a["scale"]))
                for r in np.nonzero(op[1:] != op[:-1])[0] + 1:
                    f = int(r - STATE_OFFSET)
                    kind = "open" if op[r] else "close"
                    inside = [d for d, s0, s1 in spans if s0 - 3 <= f < s1 + 3 and d.startswith(kind)]
                    rec.append({"task": task, "episode_index": int(ep.episode_index), "obj": o, "flip_frame": f,
                                "direction": "F->T" if op[r] else "T->F", "in_matching_skill": bool(inside),
                                "skill": inside[0] if inside else "|".join(d for d, s0, s1 in spans if s0 <= f < s1)})
    df = pd.DataFrame(rec)
    df.to_csv(out, index=False)
    print(df.groupby(["task", "direction"]).in_matching_skill.agg(["sum", "count"]))
    print(df[~df.in_matching_skill])


if __name__ == "__main__":
    main(sys.argv[1])
