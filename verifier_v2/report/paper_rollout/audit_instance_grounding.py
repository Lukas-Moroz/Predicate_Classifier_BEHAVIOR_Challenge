"""Count indistinguishable scored can queries in the existing v3 detector comparison."""
import json
from pathlib import Path

import pandas as pd

source = Path(__file__).resolve().parents[2] / "rollout_eval/scores/detector_v3_v3joint_thrv2/per_frame.parquet"
crop = ["query_text", "crop_x0", "crop_y0", "crop_x1", "crop_y1"]
keys = ["run", "episode", "step"]
rows = pd.read_parquet(source, columns=["task_id", "visible_scored", "atom_key", "label", "logit", *keys, *crop])
trash = rows[rows.task_id.eq(1) & rows.visible_scored]
assert trash.label.isin((0, 1)).all()
groups = trash.groupby(keys)
multiple = groups.atom_key.nunique().ge(2)
same_input = groups[crop].nunique().eq(1).all(axis=1)
mixed_truth = groups.label.nunique().gt(1)
same_score = groups.logit.max().sub(groups.logit.min()).lt(1e-6)
print(json.dumps({
    "scored_trash_steps_with_multiple_atoms": int(multiple.sum()),
    "multiple_atom_steps_with_identical_query_and_crop": int((multiple & same_input).sum()),
    "multiple_atom_steps_with_mixed_truth": int((multiple & mixed_truth).sum()),
    "mixed_truth_steps_with_identical_query_crop_and_logit_within_1e_6":
        int((multiple & mixed_truth & same_input & same_score).sum()),
}, indent=2))
