"""build/ (Codex, unchanged) + led_lag.jsonl -> samples.parquet, samples_extra.parquet.
Labels stay the simulator ToggledOn bit. Adds extras columns toggle_row, rows_since_toggle, first_green_row and the
flag `led_not_yet_visible` on label-1 rows whose crop does not yet show the green indicator (hard examples, kept)."""
import json
import pandas as pd

s = pd.read_parquet("build/samples.parquet")
x = pd.read_parquet("build/samples_extra.parquet")
lag = {(d["task"], d["episode_id"]): d for d in map(json.loads, open("led_lag.jsonl"))}
key = list(zip(s.task_id, s.episode_id))
x["toggle_row"] = [lag[k]["toggle_row"] for k in key]
x["first_green_row"] = [lag[k]["first_green_row"] for k in key]
x["rows_since_toggle"] = x.raw_row - x.toggle_row
late = (s.label == 1) & (x.raw_row < x.first_green_row)
s["flags"] = [f + ("|" if f and l else "") + ("led_not_yet_visible" if l else "") for f, l in zip(s["flags"], late)]
s.to_parquet("samples.parquet", index=False)
x.to_parquet("samples_extra.parquet", index=False)
print(len(s), "rows;", int(late.sum()), "label-1 rows flagged led_not_yet_visible")
print(s.groupby(["split", "task_id", "label"]).size().unstack(fill_value=0).to_string())
