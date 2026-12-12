"""Merge: existing ../data (unchanged rows, splits unchanged) + new tasks (work/samples_new_only.parquet) ->
samples.parquet, samples_extra.parquet; checks; writes evidence/summary_v2.json with count tables for DATA_REPORT.md."""
import json
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import DATA, OLD

old_s = pd.read_parquet(OLD / "samples.parquet")
old_x = pd.read_parquet(OLD / "samples_extra.parquet")
new_s = pd.read_parquet(DATA / "work/samples_new_only.parquet")
new_x = pd.read_parquet(DATA / "work/samples_extra_new_only.parquet")
assert not set(old_s.task_id) & set(new_s.task_id), "new tasks overlap existing tasks"
s = pd.concat([old_s, new_s], ignore_index=True)
x = pd.concat([old_x, new_x], ignore_index=True)
assert s.sample_id.is_unique and set(s.sample_id) == set(x.sample_id)
# existing episodes: split unchanged
chk = old_s[["task_id", "episode_id", "split"]].drop_duplicates().merge(
    s[["task_id", "episode_id", "split"]].drop_duplicates(), on=["task_id", "episode_id"], suffixes=("_old", "_new"))
assert (chk.split_old == chk.split_new).all() and len(chk) == len(old_s[["task_id", "episode_id"]].drop_duplicates())
# no episode in two splits; held-out tasks wholly held out
es = s.groupby(["task_id", "episode_id"]).split.nunique()
assert (es == 1).all()
ts = s.groupby("task_id").split.agg(lambda v: set(v))
assert all(("test_heldout_task" in v) == (v == {"test_heldout_task"}) for v in ts)
# held-out model absent from training tasks
mod = s.merge(x[["sample_id", "model"]], on="sample_id")
assert not ((mod.model == "lkxmne") & (mod.split != "test_heldout_task")).any()
s = s.sort_values(["task_id", "episode_id", "frame", "args"]).reset_index(drop=True)
x = x.set_index("sample_id").loc[s.sample_id].reset_index()
s.to_parquet(DATA / "samples.parquet", index=False)
x.to_parquet(DATA / "samples_extra.parquet", index=False)
m = s.merge(x[["sample_id", "model", "registry_category", "role"]], on="sample_id")
tab = lambda g: {" | ".join(map(str, k)): int(v) for k, v in m.groupby(g).size().items()}
summ = {"rows": len(s), "tasks": sorted(map(int, s.task_id.unique())), "scenes": sorted(s.scene.unique()),
        "models": sorted(m.model.unique()), "target_models": sorted(m[m.role == "target"].model.unique()),
        "by_split_label": tab(["split", "label"]), "by_task_split_label": tab(["task_id", "scene", "split", "label"]),
        "by_scene_split_label": tab(["scene", "split", "label"]), "by_category_split_label": tab(["object_category", "split", "label"]),
        "clean_by_split_label": {" | ".join(map(str, k)): int(v) for k, v in m[m["flags"] == ""].groupby(["split", "label"]).size().items()},
        "heldout_tasks": sorted(map(int, s[s.split == "test_heldout_task"].task_id.unique())),
        "existing_rows_unchanged": int(len(old_s)), "new_rows": int(len(new_s))}
json.dump(summ, open(DATA / "evidence/summary_v2.json", "w"), indent=1)
print(json.dumps({k: summ[k] for k in ("rows", "tasks", "scenes", "models", "heldout_tasks")}, indent=1))
