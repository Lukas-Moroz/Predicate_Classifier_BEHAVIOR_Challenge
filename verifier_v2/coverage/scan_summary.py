"""Summarize raw_scan/scan_*.json -> raw_scan_summary.csv + printed headline (versions, sizes, unresolved goal objects)."""
import json, glob, collections
from pathlib import Path
import pandas as pd
C = Path(__file__).resolve().parent
rows = []
for f in sorted(glob.glob(str(C / "raw_scan/scan_*.json"))):
    r = json.load(open(f))
    if "error" in r: rows.append({"task": r["task"], "error": r["error"]}); continue
    v = r["versions"] or {}
    cats = sorted({(o["category"] or "?") for o in r["goal_objects"].values()})
    rows.append({"task": r["task"], "task_id": r["task_id"], "og_version": v.get("omnigibson", {}).get("version"),
                 "og_dataset": v.get("og_dataset", {}).get("version"), "raw_MB_ep1": round(r["raw_bytes"] / 1e6, 1),
                 "mean_len_frames": round(r["mean_len"]), "n_goal_objects": len(r["goal_objects"]),
                 "goal_categories": "|".join(cats), "unresolved": "|".join(r["unresolved"])})
D = pd.DataFrame(rows).sort_values("task"); D.to_csv(C / "raw_scan_summary.csv", index=False)
print("errors", D.get("error", pd.Series(dtype=str)).notna().sum())
print(D.og_version.value_counts().to_dict()); print(D.og_dataset.value_counts().to_dict())
print("raw MB/ep mean", D.raw_MB_ep1.mean().round(1), "median", D.raw_MB_ep1.median(), "max", D.raw_MB_ep1.max())
print("tasks with unresolved goal objects", (D.unresolved != "").sum(), D[D.unresolved != ""][["task", "unresolved"]].head(12).to_string(index=False))
