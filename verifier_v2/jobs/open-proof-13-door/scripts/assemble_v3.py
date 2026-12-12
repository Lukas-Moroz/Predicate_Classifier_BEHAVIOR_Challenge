"""coverage/open_v3 assemble (derived from data_open_v2/scripts/assemble_new.py, 2026-12-02). Changes marked # v3:
  (1) TRUTH LABELS: label = label_raw (simulator Open at row f-2) for every row; offset_ambiguous / near_threshold* stay FLAGS
      (user decision 2026-12-01; same as train_sets/open_v2_truth). (2) SPLITS: episodes present in train_sets/open_v2,
      data_relational/ or data_state/ keep their split; new episodes of held-out tasks -> test_heldout_task; all other new
      episodes -> train (val/test_episode sets stay exactly as in open_v2, so earlier numbers stay comparable).
  (3) outputs: work/samples_v3.parquet, work/samples_extra.parquet, evidence/assemble_summary_v3.json.
Stage C: join candidates (stage A) with depth QC (stage B), apply visibility filter, flags, -1 rules and episode splits;
write samples.parquet (exact README schema) + samples_extra.parquet (provenance/QC sidecar, keyed by sample_id).

Visibility filter (label-symmetric): keep a row iff the depth check ran and the closed-object box was hit by >= 10 grid
rays and <= 50% of them see something >= 0.8 m in front of the box (wall / other furniture). Rows whose depth video is
missing would be kept with flag `occlusion_unchecked` (none expected).
Label rules: label = BDDL Open at raw row f-2; -1 if Open differs anywhere in rows f-3..f-1 (`offset_ambiguous`) or if
the most-open relevant joint is within +-1% of range of the 5% threshold (`near_threshold_strict`).
Usage: assemble.py
"""
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.path[0])
from common import CATEGORY, DATA  # noqa: E402

SEED = 0
README_COLS = ["sample_id", "task_id", "task_name", "scene", "episode_id", "frame", "camera", "video_path",
               "crop_x0", "crop_y0", "crop_x1", "crop_y1", "crop_source", "predicate", "args", "object_category",
               "query_text", "label", "flags", "t_seconds", "phase_name", "split"]
from tasks_config import HELDOUT_NEW  # noqa: E402
V = DATA.parents[1]  # coverage/open_v3: verifier_v2


def inherited_splits():
    """Splits of episodes that already exist in data_relational/ or data_state/ (new tasks must match them)."""
    res = {}
    for d in ("train_sets/open_v2", "data", "data_relational", "train_sets/inside_v2", "train_sets/toggled_v1", "data_relational/ontop_v2", "data_state"):  # v3: open_v2 splits inherited first
        p = V / d / "samples.parquet"
        if not p.exists():
            continue
        k = pd.read_parquet(p, columns=["task_id", "episode_id", "split"]).drop_duplicates()
        for t, e, sp in k.itertuples(index=False, name=None):
            if res.setdefault((t, e), sp) != sp:
                raise ValueError(f"inherited splits disagree for {(t, e)}")
    return res


def splits_for(task, eps, inh):
    if task in HELDOUT_NEW:
        bad = [e for e in eps if inh.get((task, e), "test_heldout_task") != "test_heldout_task"]
        assert not bad, ("held-out task has inherited non-heldout episodes", task, bad)
        return {e: "test_heldout_task" for e in eps}
    eps = sorted(eps)
    out = {e: "train" for e in eps}  # v3: new episodes of pool tasks -> train
    if not any((task, e) in inh for e in eps):  # v3: a task with no inherited episodes (14, 33): seeded 1 val + 1 test_episode
        perm = np.random.default_rng(SEED + task).permutation(len(eps))
        for rank, i in enumerate(perm[:2]):
            out[eps[i]] = "val" if rank == 0 else "test_episode"
    for e in eps:
        if (task, e) in inh:
            assert inh[(task, e)] != "test_heldout_task", ("inherited held-out episode in a training task", task, e)
            out[e] = inh[(task, e)]
    return out


def main():
    parts = []
    for cp in sorted((DATA / "work").glob("cand_task*.parquet")):
        t = cp.stem.split("task")[1]
        ct = pd.read_parquet(cp)
        dp = sorted((DATA / "work").glob(f"depth_task{t}_*.parquet"))
        assert dp, f"no depth results for task {t}"
        dt = pd.concat([pd.read_parquet(p) for p in dp]).set_index("cand_index")
        assert dt.index.is_unique
        assert set(dt.index) == set(ct.index), f"incomplete depth rows for task {t}"
        parts.append(ct.join(dt, how="left"))
    c = pd.concat(parts, ignore_index=True)
    n0 = len(c)
    has_depth = c.n_hit.notna()
    vis = has_depth & (c.n_hit >= 10) & (c.frac_near_far <= 0.5)
    keep = vis | ~has_depth
    dropped = c[~keep]
    c = c.copy()
    flags = [[] for _ in range(len(c))]

    def add(mask, name):
        for i in np.nonzero(mask.values)[0]:
            flags[i].append(name)

    near_loose = (c.open_frac - 0.05).abs() <= 0.02
    near_strict = (c.open_frac - 0.05).abs() <= 0.01
    add(~keep, "not_visible")
    add(c.offset_ambiguous, "offset_ambiguous")
    add(near_strict, "near_threshold_strict")
    add(near_loose & ~near_strict, "near_threshold")
    add(c.limit_sensitive, "limit_sensitive")
    add((c.rows_to_flip <= 3) & ~c.offset_ambiguous, "transition_window")
    add(c.in_frac < 0.6, "crop_clipped")  # <60% of the projected box inside the image (incl. close-ups)
    add(c.n_hit.notna() & (c.frac_near_far > 0.2), "partly_occluded")
    add(c.n_hit.notna() & (c.frac_near_any > 0.5), "near_occluder")  # >50% of box rays see something in front (arm, open door, furniture)
    add(c.n_hit.isna(), "occlusion_unchecked")
    c["flags"] = [",".join(f) for f in flags]
    c["label"] = c.label_raw.astype(int)  # v3: truth label
    split = {}
    inh = inherited_splits()
    for t, g in c.groupby("task_id"):
        split |= {(t, e): s for e, s in splits_for(t, g.episode_id.unique().tolist(), inh).items()}
    c["split"] = [split[(t, e)] for t, e in zip(c.task_id, c.episode_id)]
    c["sample_id"] = [f"t{t:04d}_e{e}_f{f:05d}_{o}" for t, e, f, o in zip(c.task_id, c.episode_id, c.frame_in_episode, c.obj)]
    assert c.sample_id.is_unique
    c["camera"] = "head"
    c["crop_source"] = "sim_projected"
    c["predicate"] = "open"
    c["args"] = c.obj
    c["object_category"] = c.registry_category.map(lambda k: CATEGORY[k][0])
    c["query_text"] = c.registry_category.map(lambda k: CATEGORY[k][1])
    c["phase_name"] = c.phase_name.astype(str)
    c = c.sort_values(["task_id", "episode_id", "frame", "obj"]).reset_index(drop=True)
    out = c[README_COLS].copy()
    for k in ["task_id", "episode_id", "frame", "crop_x0", "crop_y0", "crop_x1", "crop_y1", "label"]:
        out[k] = out[k].astype("int64")
    out["t_seconds"] = out.t_seconds.astype("float64")
    out.to_parquet(DATA / "work/samples_v3.parquet", index=False)
    extra = c[["sample_id", "raw_episode_id", "frame_in_episode", "raw_row", "registry_category", "model", "role",
               "label_raw", "open_frac", "offset_ambiguous", "limit_sensitive", "rows_to_flip", "serialized_this_row",
               "raw_x0", "raw_y0", "raw_x1", "raw_y1", "in_frac", "depth_ctr", "dense_window", "n_hit",
               "frac_consistent", "frac_near_any", "frac_near_far", "frac_beyond"]]
    extra.to_parquet(DATA / "work/samples_extra.parquet", index=False)
    summ = {
        "n_candidates": int(n0), "n_dropped_not_visible_depth": int(len(dropped)),
        "dropped_by_task_role_label": {f"{k[0]}|{k[1]}|{k[2]}": int(v) for k, v in
                                       dropped.groupby(["task_id", "role", "label_raw"]).size().items()},
        "n_rows": int(len(out)),
        "by_split_label": {f"{k[0]}|{k[1]}": int(v) for k, v in out.groupby(["split", "label"]).size().items()},
        "by_task_split_label": {f"{k[0]}|{k[1]}|{k[2]}": int(v) for k, v in out.groupby(["task_id", "split", "label"]).size().items()},
        "by_split_category_label": {f"{k[0]}|{k[1]}|{k[2]}": int(v) for k, v in out.groupby(["split", "object_category", "label"]).size().items()},
        "by_task_role_label": {f"{k[0]}|{k[1]}|{k[2]}": int(v) for k, v in c.groupby(["task_id", "role", "label"]).size().items()},
        "episodes_by_task_split": {f"{k[0]}|{k[1]}": sorted(map(int, v)) for k, v in
                                   c.groupby(["task_id", "split"]).episode_id.unique().items()},
        "flag_counts": pd.Series([f for fl in flags for f in fl]).value_counts().to_dict(),
        "n_clean": int((out["flags"] == "").sum()),
        "objects": {f"{k[0]}|{k[1]}": int(v) for k, v in c.groupby(["task_id", "obj"]).size().items()},
        "closed_rows_depth_consistency_median": float(c[(c.label_raw == 0) & c.n_hit.notna()].frac_consistent.median()),
    }
    json.dump(summ, open(DATA / "evidence/assemble_summary_v3.json", "w"), indent=1)
    print(json.dumps({k: summ[k] for k in ("n_candidates", "n_dropped_not_visible_depth", "n_rows", "by_split_label",
                                           "flag_counts", "n_clean", "closed_rows_depth_consistency_median")}, indent=1))


if __name__ == "__main__":
    main()
