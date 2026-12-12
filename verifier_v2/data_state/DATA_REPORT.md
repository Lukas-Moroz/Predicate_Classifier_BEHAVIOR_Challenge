# data_state DATA_REPORT — `toggled_on` labels (2026-11-30)

Files: `samples.parquet` (9,905 rows, shared schema, predicate `toggled_on`), `samples_extra.parquet`
(raw state sidecar: `toggle_value_raw`, `hand_in_marker_steps_raw`, `raw_row`, `state_source_row`, `toggle_row`,
`rows_since_toggle`, `first_green_row`, …), `episodes.jsonl` is in `build/`, `contact_sheet_toggle_events.png`
(crops −30…+30 rows around the press, first episode of each task), `dataset.sha256`. `build/` = Codex's untouched
output; top level = `build/` + `finalize.py` (adds flag `led_not_yet_visible` and extras columns).

## Counts (rows)
| split | task | label 0 | label 1 |
|---|---|---|---|
| train | 0 radio | 669 | 353 |
| train | 70 microwave | 2921 | 140 |
| train | 77 modem | 1066 | 225 |
| val | 0 | 182 | 116 |
| val | 70 | 599 | 35 |
| val | 77 | 291 | 42 |
| test_episode | 0 | 172 | 87 |
| test_episode | 70 | 879 | 38 |
| test_episode | 77 | 198 | 37 |
| test_heldout_task | 89 fax machine | 967 | 888 |

Episodes: 6 per task, 24 total. Per task: rank 0 → test_episode, rank 1 → val, rest train (task 89 all held out);
episodes already in `data/` / `data_relational/` (task 70, 6 episodes) inherit their split there (0 mismatches).
No `-1` labels. Flags: 2,750 `crop_clipped`, 77 `near_toggle_transition` (48 also `offset_ambiguous`),
154 `led_not_yet_visible`. Label is the simulator ToggledOn bit throughout.

## Caveats
- One monotone 0→1 flip per episode; positives are only post-press frames, ~7 rows (up to 35) of which show no green yet.
- Class balance is very different per task (task 70: 4 % positive; task 89: 48 %). Evaluate per task.
- Held-out task 89 has a different scene/asset (facsimile_180) from the train tasks (3 distinct assets, so asset
  diversity is small: radio wxnicr, microwave hjjxmi, modem axqxsv).
- Query text: "the radio / microwave / modem / fax machine is turned on". Raw hdf5 versions: task 0 OG 3.7.0-alpha,
  others 3.8.0 (pinned HF revisions in `fetch_state_tasks.py`).

## Rebuild (CPU, container)
```
cd verifier_v2/data_state
bash fetch...  python fetch_state_tasks.py 0 70 77 89 --episodes 6        # host python w/ requests; HF token
bash run_python_ro.sh build_toggles.py build_new --episodes 6               # refuses to overwrite build/
bash run_python_ro.sh led_lag.py > led_lag.jsonl
bash run_python_ro.sh finalize.py && bash run_python_ro.sh contact_sheet.py build contact_sheet_toggle_events.png
```
(`run_python_ro.sh` = Codex's `run_python.sh` plus a read-only bind of `verifier_v2/` so `data/` and `data_relational/`
are visible for the split inheritance.) Note: `finalize.py` reads `build/`; point it at the new dir if rebuilding.
