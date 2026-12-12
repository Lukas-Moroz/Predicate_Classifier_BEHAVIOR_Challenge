"""Combine the HF listings, the remote presence check and the annotation summaries into the inventory tables.

Inputs (all under evidence/, produced by the other scripts in this directory):
  hf_listings/behavior-1k__2026-challenge-rawdata/task-*.json      file list + LFS sha256 (2026 raw data)
  hf_listings/behavior-1k__2025-challenge-rawdata/task-*.json      file list + LFS sha256 (2025 raw data)
  presence_check_2026_rawdata.jsonl                                 per-file marker presence (remote, read-only)
  annotation_summaries_2026_demos.jsonl                             per-demo skill-annotation summary
  ../../predicate_implementation_audit/evidence/goal_atoms_four_predicates.csv   (goal predicates per task)
Outputs:
  grasp_marker_inventory.csv            one row per task (deliverable)
  evidence/per_demo_inventory.csv       one row per demonstration (20,000)
  evidence/inventory_totals.json        totals used in grasp_marker_audit.md
"""

import collections
import csv
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EV = os.path.join(BASE, "evidence")
GOALS = os.path.join(BASE, "..", "predicate_implementation_audit", "evidence", "goal_atoms_four_predicates.csv")
TASKS = "/mnt/lustre/koa/scratch/lmoroz/og/data/2026-challenge-task-instances/metadata/task.jsonl"
PRE_FEATURE_VERSIONS_NOTE = "OmniGibson version string < 3.8.0 (3.8.0 began 2026-03-25, before #2119 on 2026-04-19)"

SKILLS = {
    "inside": {"place in", "place in next to", "insert"},
    "ontop": {"place on", "place on next to"},
    "nextto": {"place on next to", "place in next to"},
    "open": {"open door", "open drawer", "open lid", "close door", "close drawer", "close lid"},
    "grasped": {"pick up from"},
}


def load_listing(repo):
    out = {}
    for p in glob.glob(os.path.join(EV, "hf_listings", repo, "task-*.json")):
        for e in json.load(open(p)):
            if e["type"] == "file" and e["path"].endswith(".hdf5"):
                out[e["path"]] = e
    return out


def load_jsonl(path):
    out = {}
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            if "error" not in r or r["path"] not in out:
                out[r["path"]] = r
    return out


def version_tuple(v):
    try:
        return tuple(int(x) for x in v.split("-")[0].split("."))
    except Exception:
        return None


def main():
    tasks = {json.loads(l)["task_index"]: json.loads(l)["task_name"] for l in open(TASKS)}
    r26 = load_listing("behavior-1k__2026-challenge-rawdata")
    r25 = load_listing("behavior-1k__2025-challenge-rawdata")
    sha25 = {e["lfs"]["oid"] for e in r25.values()}
    pres = load_jsonl(os.path.join(EV, "presence_check_2026_rawdata.jsonl"))
    ann = {r["path"].replace("annotations/", "").replace(".json", ".hdf5"): r
           for r in load_jsonl(os.path.join(EV, "annotation_summaries_2026_demos.jsonl")).values()}
    goal_preds = collections.defaultdict(set)
    for row in csv.DictReader(open(GOALS)):
        goal_preds[row["task_id"]].add(row["predicate"])

    demo_rows = []
    for path in sorted(r26):
        e = r26[path]
        t = int(path[5:9])
        p = pres.get(path, {})
        a = ann.get(path, {})
        reuse = "identical_to_2025" if e["lfs"]["oid"] in sha25 else ("replaced_original" if t < 50 else "new_task")
        groups = p.get("groups") or {}
        rg = groups.get(p.get("replayed_group"), {}) if groups else {}
        any_marker = any(g.get("status") == "marker_present" for g in groups.values())
        ver = p.get("og_version")
        vt = version_tuple(ver) if ver else None
        pre_feature = reuse == "identical_to_2025" or (vt is not None and vt < (3, 8, 0))
        status = rg.get("status")
        if "error" in p and not groups:
            grasp_class = "unreadable"
        elif status == "marker_present":
            grasp_class = "A_marker_present"
        elif status == "no_close_command":
            grasp_class = "C_no_grasp_command"
        elif status == "no_marker_probed" and pre_feature:
            grasp_class = "B_pre_feature_no_marker"
        elif status == "no_marker_probed":
            grasp_class = "D_inconclusive"
        else:
            grasp_class = f"other_{status}"
        skills = a.get("skill_counts") or {}
        row = {
            "file": path,
            "task_index": t,
            "task_name": tasks.get(t),
            "cohort": "original_50" if t < 50 else "new_50",
            "reuse_vs_2025": reuse,
            "bytes": e["size"],
            "sha256": e["lfs"]["oid"],
            "og_version": ver,
            "pre_feature_recording": pre_feature,
            "grasping_mode": p.get("grasping_mode"),
            "n_demo_groups": p.get("n_demo_groups"),
            "replayed_group": p.get("replayed_group"),
            "replayed_frames": rg.get("frames"),
            "replayed_status": status,
            "replayed_close_command_frames": rg.get("close_command_frames"),
            "marker_in_replayed_group": status == "marker_present",
            "marker_in_any_group": any_marker,
            "first_marker_frame": rg.get("first_hit_frame"),
            "first_marker_object": rg.get("hit_object"),
            "n_rollback_groups": sum(g.get("n_rollbacks", 0) for g in groups.values()),
            "grasp_class": grasp_class,
            "probe_error": p.get("error", ""),
            "ann_present": bool(a) and "error" not in a,
            "ann_task_duration": a.get("task_duration"),
            "ann_frames_match_hdf5": (a.get("task_duration") == rg.get("frames")) if a and rg.get("frames") else None,
            "ann_n_pickups": a.get("n_pickups"),
            "ann_n_carries": a.get("n_carries_closed"),
            "ann_carry_frames": a.get("carry_frames"),
            "ann_picked_objects": ";".join(a.get("picked_objects") or []),
        }
        for pred, names in SKILLS.items():
            row[f"ann_{pred}_skill_segments"] = sum(skills.get(s, 0) for s in names)
        for pred in ("inside", "ontop", "nextto", "open"):
            row[f"goal_has_{pred}"] = pred in goal_preds.get(tasks.get(t), set())
        demo_rows.append(row)

    with open(os.path.join(EV, "per_demo_inventory.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(demo_rows[0].keys()))
        w.writeheader()
        w.writerows(demo_rows)

    replayable = lambda r: r["replayed_status"] in ("marker_present", "no_close_command", "no_marker_probed")
    task_rows = []
    for t in range(100):
        rs = [r for r in demo_rows if r["task_index"] == t]
        c = collections.Counter(r["grasp_class"] for r in rs)
        row = {
            "task_index": t,
            "task_name": tasks.get(t),
            "cohort": "original_50" if t < 50 else "new_50",
            "n_demos": len(rs),
            "n_identical_to_2025": sum(r["reuse_vs_2025"] == "identical_to_2025" for r in rs),
            "n_replaced_vs_2025": sum(r["reuse_vs_2025"] == "replaced_original" for r in rs),
            "n_new_recordings": sum(r["reuse_vs_2025"] == "new_task" for r in rs),
            "og_versions": ";".join(f"{k}:{v}" for k, v in sorted(collections.Counter(r["og_version"] for r in rs).items(), key=lambda x: str(x[0]))),
            "n_probed": sum(1 for r in rs if r["replayed_status"] is not None),
            "n_marker_present": c["A_marker_present"],
            "n_marker_in_any_group": sum(r["marker_in_any_group"] for r in rs),
            "n_no_marker_pre_feature": c["B_pre_feature_no_marker"],
            "n_no_grasp_command": c["C_no_grasp_command"],
            "n_inconclusive": c["D_inconclusive"],
            "n_unreadable_or_other": sum(v for k, v in c.items() if not k[:2] in ("A_", "B_", "C_", "D_")),
            "n_with_rollbacks": sum(r["n_rollback_groups"] > 0 for r in rs),
            "n_ann_present": sum(r["ann_present"] for r in rs),
            "n_ann_frames_match_hdf5": sum(r["ann_frames_match_hdf5"] is True for r in rs),
            "n_demos_with_pickup": sum((r["ann_n_pickups"] or 0) > 0 for r in rs),
            "total_pickup_segments": sum(r["ann_n_pickups"] or 0 for r in rs),
            "n_demos_with_carry": sum((r["ann_n_carries"] or 0) > 0 for r in rs),
        }
        for pred in ("inside", "ontop", "nextto", "open"):
            row[f"goal_has_{pred}"] = any(r[f"goal_has_{pred}"] for r in rs)
        for pred in ("inside", "ontop", "nextto", "open", "grasped"):
            row[f"n_demos_{pred}_skill"] = sum(r[f"ann_{pred}_skill_segments"] > 0 for r in rs)
        n_rep = sum(replayable(r) for r in rs)
        row["n_replayable"] = n_rep
        for pred in ("inside", "ontop", "nextto", "open"):
            row[f"usable_{pred}_goal_task"] = n_rep if row[f"goal_has_{pred}"] else 0
        row["usable_grasped_gt_constraint"] = c["A_marker_present"]
        row["grasped_needs_fallback"] = c["B_pre_feature_no_marker"] + c["D_inconclusive"]
        task_rows.append(row)

    with open(os.path.join(BASE, "grasp_marker_inventory.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(task_rows[0].keys()))
        w.writeheader()
        w.writerows(task_rows)

    def tot(sel, key):
        return sum(r[key] for r in task_rows if sel(r))

    totals = {}
    for name, sel in (("all", lambda r: True), ("original_50", lambda r: r["task_index"] < 50),
                      ("new_50", lambda r: r["task_index"] >= 50)):
        totals[name] = {k: tot(sel, k) for k in task_rows[0] if isinstance(task_rows[0][k], (int, bool)) and k not in ("task_index",)}
    totals["grasp_class_counts"] = dict(collections.Counter(r["grasp_class"] for r in demo_rows))
    totals["og_version_counts"] = dict(collections.Counter(str(r["og_version"]) for r in demo_rows))
    totals["og_version_by_reuse"] = {k: dict(collections.Counter(str(r["og_version"]) for r in demo_rows if r["reuse_vs_2025"] == k))
                                     for k in ("identical_to_2025", "replaced_original", "new_task")}
    totals["grasp_class_by_reuse"] = {k: dict(collections.Counter(r["grasp_class"] for r in demo_rows if r["reuse_vs_2025"] == k))
                                      for k in ("identical_to_2025", "replaced_original", "new_task")}
    totals["marker_in_rollbacks_only"] = sum(r["marker_in_any_group"] and not r["marker_in_replayed_group"] for r in demo_rows)
    totals["probe_errors"] = sum(bool(r["probe_error"]) for r in demo_rows)
    totals["note"] = PRE_FEATURE_VERSIONS_NOTE
    json.dump(totals, open(os.path.join(EV, "inventory_totals.json"), "w"), indent=1, default=str)
    print(json.dumps({k: totals[k] for k in ("grasp_class_counts", "og_version_by_reuse", "grasp_class_by_reuse", "probe_errors")}, indent=1))


if __name__ == "__main__":
    main()
